#!/usr/bin/env python3
"""Detect Type-4 (semantic) Java code clone candidates using GraphCodeBERT.

Extracts Java methods from `<repo-root>/src/main/java` using the same
tree-sitter-java AST, effective-line, boilerplate, and Type-2 token
normalization definitions as `analyze_deckard.py` and `filter_deckard.py`.

Pipeline:
  Stage 1 - Java method extraction & filtering (`src/main/java` only; body-only by default)
  Stage 2 - GraphCodeBERT embedding extraction (FP16 autocast on CUDA) & validated caching
  Stage 3 - Chunked Top-K cosine similarity retrieval
  Stage 4 - Deckard exclusion, anti-false-positive filters (size ratio, return type,
            same-name @Override, caller-callee), Type-2 lexical dissimilarity & scope tagging
"""

from __future__ import annotations

import argparse
import csv
import difflib
import hashlib
import itertools
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from contextlib import nullcontext
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

# Ensure sibling modules can be imported regardless of current working directory.
_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from analyze_deckard import (  # noqa: E402
    DEFAULT_OUT_DIR,
    DEFAULT_REPO_ROOT,
    FileCache,
    format_display_path,
    load_java_file,
    tokenize_java,
)
from filter_deckard import (  # noqa: E402
    BOILERPLATE_GETTER_SETTER_MAX_EFF_LINES,
    BOILERPLATE_METHOD_NAMES,
    CONSTRUCTOR_NODE_TYPES,
    DEFAULT_MIN_EFFECTIVE_LINES,
    GETTER_SETTER_NAME_RE,
    METHOD_NODE_TYPES,
    SCOPES,
    build_effective_prefix,
    build_java_parser,
    compute_effective_line_mask,
    count_body_effective_lines,
)

# ---------------------------------------------------------------------------
# Constants & Patterns
# ---------------------------------------------------------------------------

DEFAULT_DECKARD_FRAGMENTS = Path("hasil_deteksi") / "filtered_deckard_fragments.csv"
DEFAULT_MODEL_NAME = "microsoft/graphcodebert-base"
DEFAULT_MAX_EFFECTIVE_LINES = 100
DEFAULT_MAX_SIZE_RATIO = 2.0
DEFAULT_BATCH_SIZE = 16
DEFAULT_MAX_LENGTH = 512
DEFAULT_TOP_K = 20
DEFAULT_MIN_SEM_SIM = 0.75
DEFAULT_MAX_LEX_SIM = 0.50
DEFAULT_SAMPLE_TOP_N = 25
DEFAULT_MAX_EXPORT_PAIRS = 3000
RETRIEVAL_CHUNK_SIZE = 512

CACHE_EMBEDDINGS_FILENAME = "graphcodebert_method_embeddings.npz"
CACHE_META_FILENAME = "graphcodebert_methods_meta.json"

# Extend Deckard boilerplate method names with Java serialization hooks.
TYPE4_BOILERPLATE_METHOD_NAMES: frozenset[str] = BOILERPLATE_METHOD_NAMES | frozenset(
    {"writeObject", "readObject"}
)

TYPE_DECL_NODE_TYPES: frozenset[str] = frozenset(
    {
        "class_declaration",
        "interface_declaration",
        "enum_declaration",
        "record_declaration",
        "annotation_type_declaration",
    }
)

# Preserves Java text blocks / string / char literals while matching comments for removal.
STRIP_COMMENT_RE = re.compile(
    r'(?P<KEEP>"""[\s\S]*?(?:"""|$)|"(?:\\.|[^"\\\r\n])*"|\'(?:\\.|[^\'\\\r\n])*\')'
    r"|(?P<BLOCK_COMMENT>/\*[\s\S]*?(?:\*/|$))"
    r"|(?P<LINE_COMMENT>//[^\r\n]*)"
)


# ---------------------------------------------------------------------------
# Data Models
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class MethodRecord:
    """Represents a validated Java method extracted from `src/main/java`."""

    method_id: int
    resolved_path: Path
    file_rel_path: str
    package_name: str
    class_name: str
    method_name: str
    return_type: str
    is_override: bool
    signature: str
    start_line: int
    end_line: int
    effective_lines: int
    is_constructor: bool
    is_boilerplate: bool
    clean_body_code: str
    encode_code: str


@dataclass(frozen=True)
class Type4CandidatePair:
    """A validated Type-4 semantic clone candidate pair."""

    pair_id: int
    semantic_sim: float
    token_jaccard: float
    token_seq_ratio: float
    scope: str
    method_a: MethodRecord
    method_b: MethodRecord


@dataclass
class ExtractionStats:
    """Tracks Stage 1 Java method extraction & filtering counts."""

    java_files_scanned: int = 0
    ast_parse_errors: int = 0
    raw_methods_extracted: int = 0
    skipped_abstract_methods: int = 0
    filtered_constructors: int = 0
    filtered_short_methods: int = 0
    filtered_long_methods: int = 0
    filtered_boilerplate_methods: int = 0
    valid_methods: int = 0
    ast_error_samples: list[str] = field(default_factory=list)


@dataclass
class ValidationStats:
    """Tracks Stage 3 & Stage 4 retrieval and anti-false-positive filtering counts."""

    semantic_candidate_pairs: int = 0
    deckard_exclusion_file_found: bool = False
    deckard_excluded_pairs_loaded: int = 0
    excluded_deckard_overlap: int = 0
    after_deckard_exclusion: int = 0
    excluded_size_ratio: int = 0
    excluded_return_type: int = 0
    excluded_same_override: int = 0
    excluded_caller_callee: int = 0
    excluded_high_lexical_sim: int = 0
    final_type4_pairs: int = 0


# ---------------------------------------------------------------------------
# Comment Stripping & AST Helpers
# ---------------------------------------------------------------------------


def strip_java_comments(code: str) -> str:
    """Remove Java block/Javadoc and line comments while preserving string/char literals."""

    def _replace(match: re.Match[str]) -> str:
        if match.group("KEEP") is not None:
            return match.group("KEEP")
        if match.group("BLOCK_COMMENT") is not None:
            # Replace block comment with a single space so adjacent tokens never merge.
            return " "
        return ""

    stripped = STRIP_COMMENT_RE.sub(_replace, code)
    non_empty_lines = [line.rstrip() for line in stripped.splitlines() if line.strip()]
    return "\n".join(non_empty_lines)


def _node_text(node: Any, source_bytes: bytes) -> str:
    return source_bytes[node.start_byte : node.end_byte].decode(
        "utf-8", errors="replace"
    )


def _extract_identifier(node: Any, source_bytes: bytes, fallback: str) -> str:
    name_node = node.child_by_field_name("name")
    if name_node is not None:
        return _node_text(name_node, source_bytes).strip()
    for child in node.children:
        if child.type == "identifier":
            return _node_text(child, source_bytes).strip()
    return fallback


def _extract_package_name(root_node: Any, source_bytes: bytes) -> str:
    for child in root_node.children:
        if child.type == "package_declaration":
            for sub in child.children:
                if sub.type in ("scoped_identifier", "identifier"):
                    return _node_text(sub, source_bytes).strip()
    return "(default)"


def _extract_return_type(
    method_node: Any,
    is_constructor: bool,
    source_bytes: bytes,
) -> str:
    """Extract whitespace-normalized return type (`void`, non-`void`, or `<constructor>`)."""
    if is_constructor:
        return "<constructor>"
    type_node = method_node.child_by_field_name("type")
    if type_node is None:
        return "<unknown>"
    raw_type = strip_java_comments(_node_text(type_node, source_bytes))
    normalized = " ".join(raw_type.split())
    return normalized if normalized else "<unknown>"


def _has_override_annotation(method_node: Any, source_bytes: bytes) -> bool:
    """Return True if the method/constructor carries `@Override` (or `@java.lang.Override`)."""
    for child in method_node.children:
        if child.type != "modifiers":
            continue
        for mod in child.children:
            if mod.type not in ("marker_annotation", "annotation"):
                continue
            name_node = mod.child_by_field_name("name")
            if name_node is not None:
                ann_name = "".join(_node_text(name_node, source_bytes).split())
            else:
                ann_text = "".join(_node_text(mod, source_bytes).split())
                ann_name = ann_text.lstrip("@").split("(", 1)[0]
            if ann_name in ("Override", "java.lang.Override"):
                return True
    return False


def _extract_method_signature(
    method_node: Any,
    body_node: Any,
    source_bytes: bytes,
) -> str:
    """Extract a clean single-line method signature header before the method body."""
    header_bytes = source_bytes[method_node.start_byte : body_node.start_byte]
    header_text = strip_java_comments(header_bytes.decode("utf-8", errors="replace"))
    return " ".join(header_text.split())


def _is_boilerplate(
    method_name: str,
    is_constructor: bool,
    body_effective_lines: int,
) -> bool:
    if is_constructor:
        return False
    if method_name in TYPE4_BOILERPLATE_METHOD_NAMES:
        return True
    if (
        GETTER_SETTER_NAME_RE.match(method_name)
        and body_effective_lines <= BOILERPLATE_GETTER_SETTER_MAX_EFF_LINES
    ):
        return True
    return False


# ---------------------------------------------------------------------------
# Stage 1: Java Method Extraction (`src/main/java` only)
# ---------------------------------------------------------------------------


def extract_java_methods(
    repo_root: Path,
    file_cache: FileCache,
    min_effective_lines: int,
    max_effective_lines: int,
    exclude_boilerplate: bool,
    include_constructors: bool,
    encode_with_signature: bool,
) -> tuple[list[MethodRecord], ExtractionStats]:
    """Scan `<repo-root>/src/main/java` and extract filtered Java methods via tree-sitter."""
    src_main_dir = repo_root / "src" / "main" / "java"
    if not src_main_dir.is_dir():
        raise FileNotFoundError(
            f"Direktori sumber Java tidak ditemukan: {src_main_dir}"
        )

    parser = build_java_parser()
    stats = ExtractionStats()
    methods: list[MethodRecord] = []
    java_files = sorted(src_main_dir.rglob("*.java"))
    stats.java_files_scanned = len(java_files)

    for path in java_files:
        lines = load_java_file(path, file_cache)
        if lines is None:
            continue

        effective_mask = compute_effective_line_mask(lines)
        effective_prefix = build_effective_prefix(effective_mask)
        source_bytes = "\n".join(lines).encode("utf-8", errors="replace")

        try:
            tree = parser.parse(source_bytes)
        except Exception as exc:  # pragma: no cover - defensive guard
            stats.ast_parse_errors += 1
            if len(stats.ast_error_samples) < 10:
                stats.ast_error_samples.append(f"{path}: {exc}")
            continue

        root = tree.root_node
        package_name = _extract_package_name(root, source_bytes)
        rel_path = format_display_path(path, str(path), repo_root)
        default_class = path.stem

        # Explicit DFS stack storing (node, enclosing_class_stack)
        stack: list[tuple[Any, tuple[str, ...]]] = [(root, ())]
        while stack:
            node, class_stack = stack.pop()
            node_type = node.type
            next_class_stack = class_stack

            if node_type in TYPE_DECL_NODE_TYPES:
                cls_name = _extract_identifier(node, source_bytes, default_class)
                next_class_stack = class_stack + (cls_name,)
            elif node_type == "object_creation_expression":
                has_anon_body = any(c.type == "class_body" for c in node.children)
                if has_anon_body:
                    type_node = node.child_by_field_name("type")
                    anon_base = (
                        _node_text(type_node, source_bytes).strip()
                        if type_node is not None
                        else "Object"
                    )
                    anon_line = int(node.start_point[0]) + 1
                    next_class_stack = class_stack + (f"<anon:{anon_base}@L{anon_line}>",)

            if node_type in METHOD_NODE_TYPES or node_type in CONSTRUCTOR_NODE_TYPES:
                stats.raw_methods_extracted += 1
                is_constructor = node_type in CONSTRUCTOR_NODE_TYPES
                body_node = node.child_by_field_name("body")

                if body_node is None:
                    stats.skipped_abstract_methods += 1
                elif is_constructor and not include_constructors:
                    stats.filtered_constructors += 1
                else:
                    method_name = _extract_identifier(node, source_bytes, "<anonymous>")
                    start_line = int(node.start_point[0]) + 1
                    end_line = int(node.end_point[0]) + 1
                    eff_lines = (
                        effective_prefix[end_line] - effective_prefix[start_line - 1]
                    )

                    body_start = int(body_node.start_point[0]) + 1
                    body_end = int(body_node.end_point[0]) + 1
                    body_eff = count_body_effective_lines(
                        lines, effective_mask, body_start, body_end
                    )
                    boilerplate = _is_boilerplate(
                        method_name=method_name,
                        is_constructor=is_constructor,
                        body_effective_lines=body_eff,
                    )

                    if eff_lines < min_effective_lines:
                        stats.filtered_short_methods += 1
                    elif eff_lines > max_effective_lines:
                        stats.filtered_long_methods += 1
                    elif exclude_boilerplate and boilerplate:
                        stats.filtered_boilerplate_methods += 1
                    else:
                        raw_body = _node_text(body_node, source_bytes)
                        clean_body = strip_java_comments(raw_body)
                        if encode_with_signature:
                            raw_full = "\n".join(lines[start_line - 1 : end_line])
                            encode_code = strip_java_comments(raw_full)
                        else:
                            encode_code = clean_body

                        if not clean_body.strip() or not encode_code.strip():
                            stats.filtered_short_methods += 1
                        else:
                            class_name = (
                                ".".join(next_class_stack)
                                if next_class_stack
                                else default_class
                            )
                            return_type = _extract_return_type(
                                node, is_constructor, source_bytes
                            )
                            is_override = _has_override_annotation(node, source_bytes)
                            signature = _extract_method_signature(
                                node, body_node, source_bytes
                            )
                            methods.append(
                                MethodRecord(
                                    method_id=len(methods),
                                    resolved_path=path,
                                    file_rel_path=rel_path,
                                    package_name=package_name,
                                    class_name=class_name,
                                    method_name=method_name,
                                    return_type=return_type,
                                    is_override=is_override,
                                    signature=signature,
                                    start_line=start_line,
                                    end_line=end_line,
                                    effective_lines=eff_lines,
                                    is_constructor=is_constructor,
                                    is_boilerplate=boilerplate,
                                    clean_body_code=clean_body,
                                    encode_code=encode_code,
                                )
                            )

            if node.children:
                for child in reversed(node.children):
                    stack.append((child, next_class_stack))

    stats.valid_methods = len(methods)
    return methods, stats


# ---------------------------------------------------------------------------
# Stage 2: GraphCodeBERT Embedding Extraction & Validated Caching
# ---------------------------------------------------------------------------


def _import_numpy() -> Any:
    try:
        import numpy as np  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError(
            "Dependensi 'numpy' belum terpasang.\n"
            "Silakan instal dengan: pip install numpy"
        ) from exc
    return np


def _import_ml_deps() -> tuple[Any, Any, Any]:
    try:
        import torch  # type: ignore[import-not-found]
        from transformers import (  # type: ignore[import-not-found]
            AutoModel,
            AutoTokenizer,
        )
    except ImportError as exc:
        raise RuntimeError(
            "Dependensi 'torch' dan/atau 'transformers' belum terpasang.\n"
            "Silakan instal terlebih dahulu (contoh CPU/CUDA):\n"
            "  pip install torch transformers numpy"
        ) from exc
    return torch, AutoTokenizer, AutoModel


def compute_methods_fingerprint(methods: list[MethodRecord], encode_mode: str) -> str:
    """Compute a deterministic SHA-256 fingerprint for method ordering, spans, and encode mode."""
    hasher = hashlib.sha256()
    hasher.update(f"encode_mode={encode_mode}\n".encode("utf-8"))
    for m in methods:
        entry = (
            f"{m.method_id}|{m.file_rel_path}|{m.method_name}|{m.return_type}|"
            f"{m.is_override}|{m.start_line}|{m.end_line}|{m.effective_lines}|"
            f"{len(m.encode_code)}\n"
        )
        hasher.update(entry.encode("utf-8"))
    return hasher.hexdigest()


def try_load_cached_embeddings(
    out_dir: Path,
    model_name: str,
    max_length: int,
    encode_mode: str,
    min_effective_lines: int,
    max_effective_lines: int,
    exclude_boilerplate: bool,
    include_constructors: bool,
    methods: list[MethodRecord],
    fingerprint: str,
) -> Optional[Any]:
    """Load cached raw embeddings only when extraction & model settings match completely."""
    np = _import_numpy()
    emb_path = out_dir / CACHE_EMBEDDINGS_FILENAME
    meta_path = out_dir / CACHE_META_FILENAME

    if not (emb_path.is_file() and meta_path.is_file()):
        return None

    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None

    if (
        meta.get("model_name") != model_name
        or meta.get("max_length") != max_length
        or meta.get("encode_mode") != encode_mode
        or meta.get("min_effective_lines") != min_effective_lines
        or meta.get("max_effective_lines") != max_effective_lines
        or meta.get("exclude_boilerplate") != exclude_boilerplate
        or meta.get("include_constructors") != include_constructors
        or meta.get("num_methods") != len(methods)
        or meta.get("method_fingerprint") != fingerprint
    ):
        return None

    try:
        with np.load(emb_path) as data:
            if "embeddings" not in data:
                return None
            embeddings = np.array(data["embeddings"], dtype=np.float32)
    except OSError:
        return None

    if embeddings.ndim != 2 or embeddings.shape[0] != len(methods):
        return None
    return embeddings


def save_cached_embeddings(
    out_dir: Path,
    embeddings: Any,
    model_name: str,
    max_length: int,
    encode_mode: str,
    min_effective_lines: int,
    max_effective_lines: int,
    exclude_boilerplate: bool,
    include_constructors: bool,
    methods: list[MethodRecord],
    fingerprint: str,
) -> tuple[Path, Path]:
    """Persist raw method embeddings (.npz) and validated method metadata (.json)."""
    np = _import_numpy()
    out_dir.mkdir(parents=True, exist_ok=True)
    emb_path = out_dir / CACHE_EMBEDDINGS_FILENAME
    meta_path = out_dir / CACHE_META_FILENAME

    np.savez_compressed(emb_path, embeddings=embeddings.astype(np.float32))

    meta_payload: dict[str, Any] = {
        "model_name": model_name,
        "max_length": max_length,
        "encode_mode": encode_mode,
        "min_effective_lines": min_effective_lines,
        "max_effective_lines": max_effective_lines,
        "exclude_boilerplate": exclude_boilerplate,
        "include_constructors": include_constructors,
        "num_methods": len(methods),
        "embedding_dim": int(embeddings.shape[1]) if embeddings.ndim == 2 else 0,
        "method_fingerprint": fingerprint,
        "methods": [
            {
                "method_id": m.method_id,
                "file_rel_path": m.file_rel_path,
                "package_name": m.package_name,
                "class_name": m.class_name,
                "method_name": m.method_name,
                "return_type": m.return_type,
                "is_override": m.is_override,
                "signature": m.signature,
                "start_line": m.start_line,
                "end_line": m.end_line,
                "effective_lines": m.effective_lines,
                "is_constructor": m.is_constructor,
                "is_boilerplate": m.is_boilerplate,
            }
            for m in methods
        ],
    }
    meta_path.write_text(
        json.dumps(meta_payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return emb_path, meta_path


def _cuda_autocast_context(torch_mod: Any, use_cuda: bool) -> Any:
    """Return FP16 autocast context manager on CUDA (compatible across PyTorch versions)."""
    if not use_cuda:
        return nullcontext()
    if hasattr(torch_mod, "amp") and hasattr(torch_mod.amp, "autocast"):
        return torch_mod.amp.autocast(device_type="cuda", dtype=torch_mod.float16)
    return torch_mod.cuda.amp.autocast(dtype=torch_mod.float16)


def compute_graphcodebert_embeddings(
    methods: list[MethodRecord],
    model_name: str,
    batch_size: int,
    max_length: int,
) -> tuple[Any, str]:
    """Extract raw attention-masked mean-pooled embeddings using GraphCodeBERT.

    Uses length-bucketed batching, `torch.inference_mode()`, and FP16 autocast
    on CUDA to keep peak VRAM well within a 4 GB budget.
    """
    np = _import_numpy()
    torch, AutoTokenizer, AutoModel = _import_ml_deps()

    use_cuda = bool(torch.cuda.is_available())
    device = torch.device("cuda" if use_cuda else "cpu")
    device_label = (
        f"cuda ({torch.cuda.get_device_name(0)})" if use_cuda else "cpu"
    )

    print(f"[Stage 2] Memuat model '{model_name}' pada perangkat: {device_label} ...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModel.from_pretrained(model_name)
    model.to(device)
    model.eval()

    num_methods = len(methods)
    if num_methods == 0:
        hidden_size = int(getattr(model.config, "hidden_size", 768))
        return np.zeros((0, hidden_size), dtype=np.float32), device_label

    # Sort indices by code character length to minimize padding & peak VRAM per batch.
    order = sorted(range(num_methods), key=lambda idx: len(methods[idx].encode_code))
    hidden_size = int(getattr(model.config, "hidden_size", 768))
    raw_embeddings = np.empty((num_methods, hidden_size), dtype=np.float32)

    total_batches = (num_methods + batch_size - 1) // batch_size
    log_interval = max(1, total_batches // 10)

    with torch.inference_mode():
        for batch_idx, start in enumerate(range(0, num_methods, batch_size), start=1):
            batch_indices = order[start : start + batch_size]
            batch_texts = [methods[idx].encode_code for idx in batch_indices]

            encoded = tokenizer(
                batch_texts,
                padding=True,
                truncation=True,
                max_length=max_length,
                return_tensors="pt",
            )
            encoded = {k: v.to(device, non_blocking=use_cuda) for k, v in encoded.items()}

            with _cuda_autocast_context(torch, use_cuda):
                outputs = model(**encoded)
                hidden_states = outputs.last_hidden_state

            # Compute masked mean pooling in float32 for numerical stability.
            hidden_f32 = hidden_states.float()
            mask = encoded["attention_mask"].unsqueeze(-1).to(hidden_f32.dtype)
            pooled = (hidden_f32 * mask).sum(dim=1) / mask.sum(dim=1).clamp(min=1e-9)
            pooled_np = pooled.cpu().numpy()

            for local_pos, orig_idx in enumerate(batch_indices):
                raw_embeddings[orig_idx] = pooled_np[local_pos]

            if batch_idx == 1 or batch_idx % log_interval == 0 or batch_idx == total_batches:
                processed = min(start + batch_size, num_methods)
                print(
                    f"[Stage 2] Embedding progress: {processed:,}/{num_methods:,} "
                    f"metode ({batch_idx}/{total_batches} batch)"
                )

    del model
    if use_cuda:
        torch.cuda.empty_cache()

    return raw_embeddings, device_label


def normalize_embeddings(raw_embeddings: Any, center: bool = True) -> Any:
    """Optionally apply mean-centering (mitigating anisotropy) and L2-normalize."""
    np = _import_numpy()
    emb = np.array(raw_embeddings, dtype=np.float32, copy=True)
    if emb.shape[0] == 0:
        return emb

    if center:
        emb -= emb.mean(axis=0, keepdims=True)

    norms = np.linalg.norm(emb, axis=1, keepdims=True)
    norms = np.where(norms > 1e-12, norms, 1.0)
    emb /= norms
    return emb


# ---------------------------------------------------------------------------
# Stage 3: Chunked Top-K Semantic Candidate Retrieval
# ---------------------------------------------------------------------------


def retrieve_topk_semantic_pairs(
    norm_embeddings: Any,
    top_k: int,
    min_sem_sim: float,
    chunk_size: int = RETRIEVAL_CHUNK_SIZE,
) -> list[tuple[int, int, float]]:
    """Retrieve unique symmetric pairs `(i, j, sim)` with `i < j` and `sim >= min_sem_sim`."""
    np = _import_numpy()
    num_methods = int(norm_embeddings.shape[0])
    if num_methods < 2:
        return []

    k = min(top_k, num_methods - 1)
    pair_scores: dict[tuple[int, int], float] = {}
    emb_t = norm_embeddings.T

    for start in range(0, num_methods, chunk_size):
        end = min(start + chunk_size, num_methods)
        sim_chunk = norm_embeddings[start:end] @ emb_t  # shape: (B, N)

        for local_row in range(end - start):
            i = start + local_row
            row = sim_chunk[local_row]
            row[i] = -np.inf  # exclude self-pair

            if k < num_methods - 1:
                top_indices = np.argpartition(row, -k)[-k:]
            else:
                top_indices = np.arange(num_methods)

            for j_raw in top_indices:
                j = int(j_raw)
                if j == i:
                    continue
                score = float(row[j])
                if score < min_sem_sim:
                    continue
                pair_key = (i, j) if i < j else (j, i)
                prev = pair_scores.get(pair_key)
                if prev is None or score > prev:
                    pair_scores[pair_key] = score

    return [(i, j, sim) for (i, j), sim in pair_scores.items()]


# ---------------------------------------------------------------------------
# Stage 4: Deckard Exclusion, Anti-False-Positive Filters & Scope Tagging
# ---------------------------------------------------------------------------


def _normalize_rel_path(path_str: str) -> str:
    return path_str.strip().replace("\\", "/")


def _canonical_method_pair(
    key_a: tuple[str, str],
    key_b: tuple[str, str],
) -> tuple[tuple[str, str], tuple[str, str]]:
    return (key_a, key_b) if key_a <= key_b else (key_b, key_a)


def load_deckard_method_pairs(
    csv_path: Path,
) -> tuple[set[tuple[tuple[str, str], tuple[str, str]]], bool]:
    """Load `(file_rel_path, method_name)` pairs that co-occur in any filtered Deckard group."""
    if not csv_path.is_file():
        return set(), False

    group_members: dict[str, set[tuple[str, str]]] = defaultdict(set)
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            gid = (row.get("filtered_group_id") or "").strip()
            rel_file = _normalize_rel_path(row.get("file_rel_path") or "")
            method_name = (row.get("method_name") or "").strip()
            if gid and rel_file and method_name:
                group_members[gid].add((rel_file, method_name))

    pairs: set[tuple[tuple[str, str], tuple[str, str]]] = set()
    for members in group_members.values():
        sorted_members = sorted(members)
        for key_a, key_b in itertools.combinations(sorted_members, 2):
            pairs.add(_canonical_method_pair(key_a, key_b))
        if len(sorted_members) == 1:
            only_key = sorted_members[0]
            pairs.add((only_key, only_key))

    return pairs, True


def compute_multiset_jaccard(
    counter_a: Counter[str],
    total_a: int,
    counter_b: Counter[str],
    total_b: int,
) -> float:
    """Compute multiset (Counter) Jaccard similarity between two token sequences."""
    if total_a == 0 and total_b == 0:
        return 0.0
    intersection = sum((counter_a & counter_b).values())
    union = total_a + total_b - intersection
    return intersection / union if union > 0 else 0.0


def determine_pair_scope(method_a: MethodRecord, method_b: MethodRecord) -> str:
    """Classify location scope between two methods (`same_class`, `same_package`, `cross_package`)."""
    if method_a.file_rel_path == method_b.file_rel_path:
        return "same_class"
    if method_a.package_name == method_b.package_name:
        return "same_package"
    return "cross_package"


def _is_return_type_compatible(ret_a: str, ret_b: str) -> bool:
    """Return True if void/non-void matches and non-void return types are identical."""
    if (ret_a == "void") != (ret_b == "void"):
        return False
    return ret_a == ret_b


def validate_type4_candidates(
    methods: list[MethodRecord],
    raw_pairs: list[tuple[int, int, float]],
    deckard_fragments_csv: Path,
    max_lex_sim: float,
    max_size_ratio: float,
    allow_mismatched_return: bool,
    allow_same_override: bool,
) -> tuple[list[Type4CandidatePair], ValidationStats]:
    """Filter semantic pairs via Deckard exclusion, structural guards, and lexical dissimilarity."""
    stats = ValidationStats(semantic_candidate_pairs=len(raw_pairs))

    deckard_pairs, deckard_found = load_deckard_method_pairs(deckard_fragments_csv)
    stats.deckard_exclusion_file_found = deckard_found
    stats.deckard_excluded_pairs_loaded = len(deckard_pairs)
    if not deckard_found:
        print(
            f"[WARNING] File eksklusi Deckard tidak ditemukan: {deckard_fragments_csv}. "
            "Melanjutkan tanpa eksklusi pasangan Deckard.",
            file=sys.stderr,
        )

    # Cache compiled call regexes per method name for fast caller-callee checks.
    call_regex_cache: dict[str, re.Pattern[str]] = {}

    def method_calls(body_code: str, callee_name: str) -> bool:
        pattern = call_regex_cache.get(callee_name)
        if pattern is None:
            pattern = re.compile(rf"\b{re.escape(callee_name)}\s*\(")
            call_regex_cache[callee_name] = pattern
        return pattern.search(body_code) is not None

    # Lazily compute & cache Type-2 normalized tokens only for methods that reach lexical check.
    t2_token_cache: dict[int, tuple[str, ...]] = {}
    t2_counter_cache: dict[int, tuple[Counter[str], int]] = {}

    def get_t2_data(method_idx: int) -> tuple[tuple[str, ...], Counter[str], int]:
        tokens = t2_token_cache.get(method_idx)
        if tokens is None:
            _, tokens = tokenize_java(methods[method_idx].encode_code, strict_type2=False)
            t2_token_cache[method_idx] = tokens
            t2_counter_cache[method_idx] = (Counter(tokens), len(tokens))
        counter, total = t2_counter_cache[method_idx]
        return tokens, counter, total

    surviving_after_deckard: list[tuple[int, int, float]] = []
    for i, j, sem_sim in raw_pairs:
        m_a = methods[i]
        m_b = methods[j]
        pair_key = _canonical_method_pair(
            (_normalize_rel_path(m_a.file_rel_path), m_a.method_name),
            (_normalize_rel_path(m_b.file_rel_path), m_b.method_name),
        )
        if pair_key in deckard_pairs:
            stats.excluded_deckard_overlap += 1
            continue
        surviving_after_deckard.append((i, j, sem_sim))

    stats.after_deckard_exclusion = len(surviving_after_deckard)

    preliminary_pairs: list[tuple[float, float, float, str, MethodRecord, MethodRecord]] = []
    for i, j, sem_sim in surviving_after_deckard:
        m_a = methods[i]
        m_b = methods[j]

        # 1. Size Ratio Filter
        min_eff = min(m_a.effective_lines, m_b.effective_lines)
        max_eff = max(m_a.effective_lines, m_b.effective_lines)
        if min_eff <= 0 or (max_eff / min_eff) > max_size_ratio:
            stats.excluded_size_ratio += 1
            continue

        # 2. Return Type Filter
        if not allow_mismatched_return and not _is_return_type_compatible(
            m_a.return_type, m_b.return_type
        ):
            stats.excluded_return_type += 1
            continue

        # 3. Same-Name Cross-File @Override Filter
        if (
            not allow_same_override
            and m_a.file_rel_path != m_b.file_rel_path
            and m_a.is_override
            and m_b.is_override
            and m_a.method_name == m_b.method_name
        ):
            stats.excluded_same_override += 1
            continue

        # 4. Caller-Callee Exclusion
        if method_calls(m_a.clean_body_code, m_b.method_name) or method_calls(
            m_b.clean_body_code, m_a.method_name
        ):
            stats.excluded_caller_callee += 1
            continue

        # 5. Type-2 Normalized Lexical Dissimilarity Filter
        t2_a, cnt_a, len_a = get_t2_data(i)
        t2_b, cnt_b, len_b = get_t2_data(j)

        jaccard = compute_multiset_jaccard(cnt_a, len_a, cnt_b, len_b)
        seq_ratio = difflib.SequenceMatcher(None, t2_a, t2_b, autojunk=False).ratio()

        if max(jaccard, seq_ratio) > max_lex_sim:
            stats.excluded_high_lexical_sim += 1
            continue

        scope = determine_pair_scope(m_a, m_b)
        preliminary_pairs.append((sem_sim, jaccard, seq_ratio, scope, m_a, m_b))

    # Sort by highest semantic_sim first, then lowest lexical similarity (strongest Type-4 signal).
    preliminary_pairs.sort(
        key=lambda item: (
            -round(item[0], 6),
            max(item[1], item[2]),
            item[4].file_rel_path,
            item[4].start_line,
            item[5].file_rel_path,
            item[5].start_line,
        )
    )

    final_pairs = [
        Type4CandidatePair(
            pair_id=idx,
            semantic_sim=sem_sim,
            token_jaccard=jaccard,
            token_seq_ratio=seq_ratio,
            scope=scope,
            method_a=m_a,
            method_b=m_b,
        )
        for idx, (sem_sim, jaccard, seq_ratio, scope, m_a, m_b) in enumerate(
            preliminary_pairs, start=1
        )
    ]
    stats.final_type4_pairs = len(final_pairs)
    return final_pairs, stats


# ---------------------------------------------------------------------------
# Summary, Markdown Inspection Report & Export
# ---------------------------------------------------------------------------


def _pct(part: int, total: int) -> float:
    return round((part / total) * 100.0, 2) if total > 0 else 0.0


def _metric_stats(values: list[float]) -> dict[str, Optional[float]]:
    if not values:
        return {"min": None, "median": None, "mean": None, "max": None}
    return {
        "min": round(min(values), 4),
        "median": round(float(statistics.median(values)), 4),
        "mean": round(float(statistics.fmean(values)), 4),
        "max": round(max(values), 4),
    }


def build_type4_summary(
    extraction_stats: ExtractionStats,
    validation_stats: ValidationStats,
    final_pairs: list[Type4CandidatePair],
    config: dict[str, Any],
) -> dict[str, Any]:
    """Build aggregate JSON summary for the Type-4 detection pipeline."""
    total_final = len(final_pairs)
    scope_counts: Counter[str] = Counter(p.scope for p in final_pairs)

    return {
        "config": config,
        "funnel": {
            "java_files_scanned": extraction_stats.java_files_scanned,
            "raw_methods_extracted": extraction_stats.raw_methods_extracted,
            "valid_methods_after_filter": extraction_stats.valid_methods,
            "semantic_candidate_pairs": validation_stats.semantic_candidate_pairs,
            "after_deckard_exclusion": validation_stats.after_deckard_exclusion,
            "final_type4_pairs": validation_stats.final_type4_pairs,
        },
        "filter_breakdown": {
            "skipped_abstract_methods": extraction_stats.skipped_abstract_methods,
            "filtered_constructors": extraction_stats.filtered_constructors,
            "filtered_short_methods": extraction_stats.filtered_short_methods,
            "filtered_long_methods": extraction_stats.filtered_long_methods,
            "filtered_boilerplate_methods": extraction_stats.filtered_boilerplate_methods,
            "deckard_exclusion_file_found": validation_stats.deckard_exclusion_file_found,
            "deckard_excluded_pairs_loaded": validation_stats.deckard_excluded_pairs_loaded,
            "excluded_deckard_overlap": validation_stats.excluded_deckard_overlap,
            "excluded_size_ratio": validation_stats.excluded_size_ratio,
            "excluded_return_type": validation_stats.excluded_return_type,
            "excluded_same_override": validation_stats.excluded_same_override,
            "excluded_caller_callee": validation_stats.excluded_caller_callee,
            "excluded_high_lexical_sim": validation_stats.excluded_high_lexical_sim,
            "ast_parse_errors": extraction_stats.ast_parse_errors,
            "ast_error_samples": extraction_stats.ast_error_samples,
        },
        "score_distributions": {
            "semantic_sim": _metric_stats([p.semantic_sim for p in final_pairs]),
            "token_jaccard": _metric_stats([p.token_jaccard for p in final_pairs]),
            "token_seq_ratio": _metric_stats([p.token_seq_ratio for p in final_pairs]),
        },
        "scope_distribution": {
            scope: {
                "count": scope_counts.get(scope, 0),
                "percentage": _pct(scope_counts.get(scope, 0), total_final),
            }
            for scope in SCOPES
        },
    }


def _read_method_source(method: MethodRecord, file_cache: FileCache) -> str:
    lines = load_java_file(method.resolved_path, file_cache)
    if lines is None:
        return method.encode_code
    return "\n".join(lines[method.start_line - 1 : method.end_line])


def export_stage1_pool_jsonl(
    final_pairs: list[Type4CandidatePair],
    file_cache: FileCache,
    jsonl_path: Path,
    max_export_pairs: int,
) -> dict[str, Any]:
    """Export top Stage-1 candidate pairs to JSONL for Stage-2 cross-encoder reranking."""
    jsonl_path.parent.mkdir(parents=True, exist_ok=True)
    selected_pairs = final_pairs[: max(0, max_export_pairs)]

    with jsonl_path.open("w", encoding="utf-8", newline="\n") as fh:
        for p in selected_pairs:
            m_a = p.method_a
            m_b = p.method_b
            record = {
                "pair_id": p.pair_id,
                "semantic_sim": round(p.semantic_sim, 6),
                "token_jaccard": round(p.token_jaccard, 6),
                "token_seq_ratio": round(p.token_seq_ratio, 6),
                "scope": p.scope,
                "file_a": m_a.file_rel_path,
                "class_a": m_a.class_name,
                "method_a": m_a.method_name,
                "signature_a": m_a.signature,
                "return_type_a": m_a.return_type,
                "is_override_a": m_a.is_override,
                "start_a": m_a.start_line,
                "end_a": m_a.end_line,
                "eff_lines_a": m_a.effective_lines,
                "body_a": m_a.clean_body_code,
                "code_a": _read_method_source(m_a, file_cache),
                "file_b": m_b.file_rel_path,
                "class_b": m_b.class_name,
                "method_b": m_b.method_name,
                "signature_b": m_b.signature,
                "return_type_b": m_b.return_type,
                "is_override_b": m_b.is_override,
                "start_b": m_b.start_line,
                "end_b": m_b.end_line,
                "eff_lines_b": m_b.effective_lines,
                "body_b": m_b.clean_body_code,
                "code_b": _read_method_source(m_b, file_cache),
            }
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")

    size_bytes = jsonl_path.stat().st_size
    size_mb = size_bytes / (1024.0 * 1024.0)
    return {
        "path": str(jsonl_path),
        "exported_pairs": len(selected_pairs),
        "max_export_pairs": max_export_pairs,
        "size_bytes": size_bytes,
        "size_mb": round(size_mb, 2),
    }


def export_type4_outputs(
    final_pairs: list[Type4CandidatePair],
    summary: dict[str, Any],
    file_cache: FileCache,
    out_dir: Path,
    sample_top_n: int,
) -> dict[str, Path]:
    """Write `type4_candidates_pairs.csv`, `type4_summary.json`, and `type4_top_samples.md`."""
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "type4_candidates_pairs.csv"
    json_path = out_dir / "type4_summary.json"
    md_path = out_dir / "type4_top_samples.md"

    # 1. Candidate pairs CSV
    fieldnames = [
        "pair_id",
        "semantic_sim",
        "token_jaccard",
        "token_seq_ratio",
        "scope",
        "file_a",
        "method_a",
        "return_type_a",
        "is_override_a",
        "start_a",
        "end_a",
        "eff_lines_a",
        "file_b",
        "method_b",
        "return_type_b",
        "is_override_b",
        "start_b",
        "end_b",
        "eff_lines_b",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for p in final_pairs:
            writer.writerow(
                {
                    "pair_id": p.pair_id,
                    "semantic_sim": f"{p.semantic_sim:.4f}",
                    "token_jaccard": f"{p.token_jaccard:.4f}",
                    "token_seq_ratio": f"{p.token_seq_ratio:.4f}",
                    "scope": p.scope,
                    "file_a": p.method_a.file_rel_path,
                    "method_a": p.method_a.method_name,
                    "return_type_a": p.method_a.return_type,
                    "is_override_a": p.method_a.is_override,
                    "start_a": p.method_a.start_line,
                    "end_a": p.method_a.end_line,
                    "eff_lines_a": p.method_a.effective_lines,
                    "file_b": p.method_b.file_rel_path,
                    "method_b": p.method_b.method_name,
                    "return_type_b": p.method_b.return_type,
                    "is_override_b": p.method_b.is_override,
                    "start_b": p.method_b.start_line,
                    "end_b": p.method_b.end_line,
                    "eff_lines_b": p.method_b.effective_lines,
                }
            )

    # 2. Summary JSON
    json_path.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # 3. Markdown manual inspection samples
    cfg = summary["config"]
    top_samples = final_pairs[: max(0, sample_top_n)]
    md_lines: list[str] = [
        "# Top Kandidat Semantic Clone (Type-4) — GraphCodeBERT",
        "",
        f"- **Model**: `{cfg['model_name']}`",
        f"- **Encode Mode**: `{cfg['encode_mode']}` | **Mean-Centering**: `{cfg['center_embeddings']}`",
        f"- **Effective Lines**: `{cfg['min_effective_lines']}..{cfg['max_effective_lines']}` "
        f"| **Max Size Ratio**: `{cfg['max_size_ratio']}`",
        f"- **Thresholds**: `semantic_sim >= {cfg['min_sem_sim']}`, "
        f"`max(token_jaccard, token_seq_ratio) <= {cfg['max_lex_sim']}`",
        f"- **Total Pasangan Type-4 Final**: `{len(final_pairs):,}` "
        f"(menampilkan `{len(top_samples)}` teratas)",
        "",
    ]

    if not top_samples:
        md_lines.append("_Tidak ada pasangan kandidat yang memenuhi kriteria threshold._")
    else:
        for p in top_samples:
            src_a = _read_method_source(p.method_a, file_cache)
            src_b = _read_method_source(p.method_b, file_cache)

            md_lines.extend(
                [
                    "---",
                    "",
                    f"## Pair #{p.pair_id} — `{p.scope}`",
                    "",
                    "| Metrik | Nilai |",
                    "| :--- | :--- |",
                    f"| `semantic_sim` (GraphCodeBERT) | **{p.semantic_sim:.4f}** |",
                    f"| `token_jaccard` (Type-2) | `{p.token_jaccard:.4f}` |",
                    f"| `token_seq_ratio` (Type-2) | `{p.token_seq_ratio:.4f}` |",
                    f"| `scope` | `{p.scope}` |",
                    f"| `return_type` (A / B) | `{p.method_a.return_type}` / `{p.method_b.return_type}` |",
                    f"| `@Override` (A / B) | `{p.method_a.is_override}` / `{p.method_b.is_override}` |",
                    "",
                    f"### Metode A — `{p.method_a.class_name}.{p.method_a.method_name}`",
                    f"- **Lokasi**: `{p.method_a.file_rel_path}:{p.method_a.start_line}-{p.method_a.end_line}` "
                    f"(`{p.method_a.effective_lines}` baris efektif)",
                    f"- **Signature**: `{p.method_a.signature}`",
                    "",
                    "```java",
                    src_a,
                    "```",
                    "",
                    f"### Metode B — `{p.method_b.class_name}.{p.method_b.method_name}`",
                    f"- **Lokasi**: `{p.method_b.file_rel_path}:{p.method_b.start_line}-{p.method_b.end_line}` "
                    f"(`{p.method_b.effective_lines}` baris efektif)",
                    f"- **Signature**: `{p.method_b.signature}`",
                    "",
                    "```java",
                    src_b,
                    "```",
                    "",
                ]
            )

    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    return {
        "pairs_csv": csv_path,
        "summary_json": json_path,
        "top_samples_md": md_path,
    }


def print_type4_report(
    summary: dict[str, Any],
    output_paths: dict[str, Path],
) -> None:
    """Print a clean terminal summary of the Type-4 detection pipeline."""
    cfg = summary["config"]
    funnel = summary["funnel"]
    brk = summary["filter_breakdown"]
    scores = summary["score_distributions"]
    scopes = summary["scope_distribution"]

    sep = "=" * 82
    sub = "-" * 82

    print(sep)
    print("RINGKASAN DETEKSI SEMANTIC CLONE (TYPE-4) — GRAPHCODEBERT")
    print(sep)
    print(f"Repo Root            : {cfg['repo_root']}")
    print(f"Model / Encode Mode  : {cfg['model_name']} | {cfg['encode_mode']}")
    print(f"Device / Cache       : {cfg['device']} | cache_used={cfg['used_embedding_cache']}")
    print(
        f"Method Filters       : eff_lines={cfg['min_effective_lines']}..{cfg['max_effective_lines']} | "
        f"excl_boilerplate={cfg['exclude_boilerplate']} | "
        f"incl_ctor={cfg['include_constructors']}"
    )
    print(
        f"Pair Guards          : max_size_ratio={cfg['max_size_ratio']} | "
        f"allow_mismatched_return={cfg['allow_mismatched_return']} | "
        f"allow_same_override={cfg['allow_same_override']}"
    )
    print(
        f"Thresholds           : top_k={cfg['top_k']} | "
        f"min_sem_sim={cfg['min_sem_sim']} | "
        f"max_lex_sim={cfg['max_lex_sim']} | "
        f"center={cfg['center_embeddings']}"
    )

    print(sub)
    print("FUNNEL DETEKSI TYPE-4:")
    print(f"  File Java dipindai (src/main/java)  : {funnel['java_files_scanned']:,}")
    print(f"  1. Total metode mentah              : {funnel['raw_methods_extracted']:,}")
    print(f"  2. Metode valid setelah filter      : {funnel['valid_methods_after_filter']:,}")
    print(f"  3. Pasangan kandidat semantik       : {funnel['semantic_candidate_pairs']:,}")
    print(f"  4. Setelah eksklusi Deckard         : {funnel['after_deckard_exclusion']:,}")
    print(f"  5. Pasangan Type-4 final            : {funnel['final_type4_pairs']:,}")

    print(sub)
    print("Rincian Penyaringan Metode (Stage 1):")
    print(f"  Metode abstrak/tanpa body           : {brk['skipped_abstract_methods']:,}")
    print(f"  Constructor dibuang                 : {brk['filtered_constructors']:,}")
    print(f"  Terlalu pendek (< min_eff_lines)    : {brk['filtered_short_methods']:,}")
    print(f"  Terlalu panjang (> max_eff_lines)   : {brk['filtered_long_methods']:,}")
    print(f"  Boilerplate dibuang                 : {brk['filtered_boilerplate_methods']:,}")

    print("\nRincian Penyaringan Pasangan (Stage 4):")
    print(
        f"  excluded_deckard_overlap            : {brk['excluded_deckard_overlap']:,} "
        f"(ref pairs: {brk['deckard_excluded_pairs_loaded']:,})"
    )
    print(f"  excluded_size_ratio                 : {brk['excluded_size_ratio']:,}")
    print(f"  excluded_return_type                : {brk['excluded_return_type']:,}")
    print(f"  excluded_same_override              : {brk['excluded_same_override']:,}")
    print(f"  excluded_caller_callee              : {brk['excluded_caller_callee']:,}")
    print(f"  excluded_high_lexical_sim           : {brk['excluded_high_lexical_sim']:,}")

    print(sub)
    print("Distribusi Skor Pasangan Type-4 Final:")
    for metric_name in ("semantic_sim", "token_jaccard", "token_seq_ratio"):
        st = scores[metric_name]
        if st["min"] is not None:
            print(
                f"  {metric_name:<16}: min={st['min']:.4f} | median={st['median']:.4f} "
                f"| mean={st['mean']:.4f} | max={st['max']:.4f}"
            )
        else:
            print(f"  {metric_name:<16}: N/A")

    print("\nDistribusi Scope Lokasi:")
    for scope in SCOPES:
        entry = scopes[scope]
        print(f"  {scope:<16}: {entry['count']:>8,} ({entry['percentage']:>6.2f}%)")

    print(sub)
    print("File Output:")
    print(f"  Pairs CSV        : {output_paths['pairs_csv']}")
    print(f"  Summary JSON     : {output_paths['summary_json']}")
    print(f"  Top Samples MD   : {output_paths['top_samples_md']}")
    stage1_export = summary.get("stage1_export")
    if stage1_export is not None:
        print(
            f"  Stage-1 JSONL    : {stage1_export['path']} "
            f"({stage1_export['exported_pairs']:,} pasangan, "
            f"{stage1_export['size_mb']:.2f} MB)"
        )
    print(sep)


# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------


def build_arg_parser() -> argparse.ArgumentParser:
    """Create and configure the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description=(
            "Detect Type-4 (semantic) Java code clone candidates on JFreeChart "
            "using GraphCodeBERT embeddings and anti-false-positive structural/lexical filters."
        )
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=DEFAULT_REPO_ROOT,
        help=f"Path lokal repositori JFreeChart (default: {DEFAULT_REPO_ROOT}).",
    )
    parser.add_argument(
        "--deckard-fragments",
        type=Path,
        default=DEFAULT_DECKARD_FRAGMENTS,
        help=(
            "Path CSV fragmen tersaring Deckard untuk eksklusi pasangan Type-1..3 "
            f"(default: {DEFAULT_DECKARD_FRAGMENTS})."
        ),
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help=f"Folder output hasil deteksi dan cache embedding (default: {DEFAULT_OUT_DIR}).",
    )
    parser.add_argument(
        "--model-name",
        type=str,
        default=DEFAULT_MODEL_NAME,
        help=f"Nama atau path lokal model Hugging Face (default: {DEFAULT_MODEL_NAME}).",
    )
    parser.add_argument(
        "--min-effective-lines",
        type=int,
        default=DEFAULT_MIN_EFFECTIVE_LINES,
        help=(
            "Minimum baris kode efektif per metode "
            f"(default: {DEFAULT_MIN_EFFECTIVE_LINES})."
        ),
    )
    parser.add_argument(
        "--max-effective-lines",
        type=int,
        default=DEFAULT_MAX_EFFECTIVE_LINES,
        help=(
            "Maksimum baris kode efektif per metode untuk menghindari truncasi 512 token "
            f"(default: {DEFAULT_MAX_EFFECTIVE_LINES})."
        ),
    )
    parser.add_argument(
        "--max-size-ratio",
        type=float,
        default=DEFAULT_MAX_SIZE_RATIO,
        help=(
            "Maksimum rasio ukuran max(eff_a, eff_b) / min(eff_a, eff_b) "
            f"(default: {DEFAULT_MAX_SIZE_RATIO})."
        ),
    )

    bp_group = parser.add_mutually_exclusive_group()
    bp_group.add_argument(
        "--exclude-boilerplate",
        dest="exclude_boilerplate",
        action="store_true",
        help=(
            "Buang metode boilerplate (equals, hashCode, toString, clone, writeObject, "
            "readObject, getter/setter <= 3 baris efektif) (default: aktif)."
        ),
    )
    bp_group.add_argument(
        "--include-boilerplate",
        dest="exclude_boilerplate",
        action="store_false",
        help="Nonaktifkan penyaringan metode boilerplate.",
    )
    parser.set_defaults(exclude_boilerplate=True)

    parser.add_argument(
        "--include-constructors",
        action="store_true",
        help="Sertakan constructor_declaration dalam ekstraksi metode (default: False).",
    )
    parser.add_argument(
        "--encode-with-signature",
        action="store_true",
        help=(
            "Sertakan anotasi, modifier, return type, nama metode, dan parameter saat "
            "ekstraksi embedding (default: False / body-only tanpa komentar)."
        ),
    )
    parser.add_argument(
        "--allow-same-override",
        action="store_true",
        help=(
            "Izinkan pasangan lintas file yang keduanya @Override dengan method_name "
            "identik (default: False / dibuang)."
        ),
    )
    parser.add_argument(
        "--allow-mismatched-return",
        action="store_true",
        help=(
            "Izinkan pasangan dengan return_type berbeda, termasuk void vs non-void "
            "(default: False / harus cocok)."
        ),
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=DEFAULT_BATCH_SIZE,
        help=f"Ukuran batch inferensi GraphCodeBERT (default: {DEFAULT_BATCH_SIZE}).",
    )
    parser.add_argument(
        "--max-length",
        type=int,
        default=DEFAULT_MAX_LENGTH,
        help=f"Panjang maksimum token per metode (default: {DEFAULT_MAX_LENGTH}).",
    )
    parser.add_argument(
        "--no-center-embeddings",
        action="store_true",
        help=(
            "Nonaktifkan mean-centering pada embedding sebelum L2-normalization "
            "(default: mean-centering aktif untuk mengurangi anisotropy)."
        ),
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=DEFAULT_TOP_K,
        help=f"Jumlah tetangga terdekat per metode yang dievaluasi (default: {DEFAULT_TOP_K}).",
    )
    parser.add_argument(
        "--min-sem-sim",
        type=float,
        default=DEFAULT_MIN_SEM_SIM,
        help=f"Ambang minimum cosine similarity GraphCodeBERT (default: {DEFAULT_MIN_SEM_SIM}).",
    )
    parser.add_argument(
        "--max-lex-sim",
        type=float,
        default=DEFAULT_MAX_LEX_SIM,
        help=(
            "Ambang maksimum kemiripan token ter-normalisasi Type-2 "
            f"(default: {DEFAULT_MAX_LEX_SIM})."
        ),
    )
    parser.add_argument(
        "--force-recompute",
        action="store_true",
        help="Paksa ekstraksi ulang embedding meskipun cache .npz sudah tersedia.",
    )
    parser.add_argument(
        "--sample-top-n",
        type=int,
        default=DEFAULT_SAMPLE_TOP_N,
        help=(
            "Jumlah pasangan teratas untuk diekspor ke file Markdown inspeksi manual "
            f"(default: {DEFAULT_SAMPLE_TOP_N})."
        ),
    )
    parser.add_argument(
        "--export-stage1-jsonl",
        type=Path,
        default=None,
        help=(
            "Opsional: path output file JSONL pool kandidat Stage-1 untuk Stage-2 "
            "cross-encoder reranking di Google Colab "
            "(contoh: hasil_deteksi/type4_stage1_pool.jsonl)."
        ),
    )
    parser.add_argument(
        "--max-export-pairs",
        type=int,
        default=DEFAULT_MAX_EXPORT_PAIRS,
        help=(
            "Batas maksimum pasangan yang ditulis ke --export-stage1-jsonl, diurutkan "
            f"dari semantic_sim tertinggi (default: {DEFAULT_MAX_EXPORT_PAIRS})."
        ),
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """CLI entry point for GraphCodeBERT Type-4 semantic clone detection."""
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if args.min_effective_lines < 1:
        print("[ERROR] --min-effective-lines harus >= 1.", file=sys.stderr)
        return 1
    if args.max_effective_lines < args.min_effective_lines:
        print(
            "[ERROR] --max-effective-lines harus >= --min-effective-lines.",
            file=sys.stderr,
        )
        return 1
    if args.max_size_ratio < 1.0:
        print("[ERROR] --max-size-ratio harus >= 1.0.", file=sys.stderr)
        return 1
    if args.batch_size < 1 or args.max_length < 8 or args.top_k < 1:
        print(
            "[ERROR] --batch-size (>=1), --max-length (>=8), dan --top-k (>=1) harus valid.",
            file=sys.stderr,
        )
        return 1
    if not (-1.0 <= args.min_sem_sim <= 1.0) or not (0.0 <= args.max_lex_sim <= 1.0):
        print(
            "[ERROR] --min-sem-sim harus di [-1.0, 1.0] dan --max-lex-sim di [0.0, 1.0].",
            file=sys.stderr,
        )
        return 1
    if args.max_export_pairs < 1:
        print("[ERROR] --max-export-pairs harus >= 1.", file=sys.stderr)
        return 1

    repo_root: Path = args.repo_root
    out_dir: Path = args.out_dir
    if not repo_root.is_dir():
        print(
            f"[ERROR] Direktori --repo-root tidak ditemukan: {repo_root}",
            file=sys.stderr,
        )
        return 1

    encode_mode = "with_signature" if args.encode_with_signature else "body_only"
    file_cache: FileCache = {}

    # Stage 1: Method extraction (`src/main/java`)
    try:
        methods, extraction_stats = extract_java_methods(
            repo_root=repo_root,
            file_cache=file_cache,
            min_effective_lines=args.min_effective_lines,
            max_effective_lines=args.max_effective_lines,
            exclude_boilerplate=args.exclude_boilerplate,
            include_constructors=args.include_constructors,
            encode_with_signature=args.encode_with_signature,
        )
    except (FileNotFoundError, RuntimeError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    print(
        f"[Stage 1] {extraction_stats.java_files_scanned:,} file dipindai | "
        f"{extraction_stats.raw_methods_extracted:,} metode mentah -> "
        f"{extraction_stats.valid_methods:,} metode valid (mode={encode_mode})."
    )

    # Stage 2: GraphCodeBERT embedding extraction or validated cache load
    fingerprint = compute_methods_fingerprint(methods, encode_mode=encode_mode)
    used_cache = False
    device_label = "cache"

    try:
        raw_embeddings = None
        if not args.force_recompute:
            raw_embeddings = try_load_cached_embeddings(
                out_dir=out_dir,
                model_name=args.model_name,
                max_length=args.max_length,
                encode_mode=encode_mode,
                min_effective_lines=args.min_effective_lines,
                max_effective_lines=args.max_effective_lines,
                exclude_boilerplate=args.exclude_boilerplate,
                include_constructors=args.include_constructors,
                methods=methods,
                fingerprint=fingerprint,
            )

        if raw_embeddings is not None:
            used_cache = True
            print(
                f"[Stage 2] Menggunakan cache embedding: "
                f"{out_dir / CACHE_EMBEDDINGS_FILENAME} ({raw_embeddings.shape})"
            )
        else:
            raw_embeddings, device_label = compute_graphcodebert_embeddings(
                methods=methods,
                model_name=args.model_name,
                batch_size=args.batch_size,
                max_length=args.max_length,
            )
            emb_path, meta_path = save_cached_embeddings(
                out_dir=out_dir,
                embeddings=raw_embeddings,
                model_name=args.model_name,
                max_length=args.max_length,
                encode_mode=encode_mode,
                min_effective_lines=args.min_effective_lines,
                max_effective_lines=args.max_effective_lines,
                exclude_boilerplate=args.exclude_boilerplate,
                include_constructors=args.include_constructors,
                methods=methods,
                fingerprint=fingerprint,
            )
            print(f"[Stage 2] Cache embedding disimpan ke: {emb_path} & {meta_path}")

        center_embeddings = not args.no_center_embeddings
        norm_embeddings = normalize_embeddings(raw_embeddings, center=center_embeddings)

        # Stage 3: Chunked Top-K retrieval
        raw_pairs = retrieve_topk_semantic_pairs(
            norm_embeddings=norm_embeddings,
            top_k=args.top_k,
            min_sem_sim=args.min_sem_sim,
            chunk_size=RETRIEVAL_CHUNK_SIZE,
        )
    except RuntimeError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    print(
        f"[Stage 3] Ditemukan {len(raw_pairs):,} pasangan kandidat semantik "
        f"(top_k={args.top_k}, min_sem_sim>={args.min_sem_sim})."
    )

    # Stage 4: Deckard exclusion, anti-false-positive guards, lexical check & scope tagging
    final_pairs, validation_stats = validate_type4_candidates(
        methods=methods,
        raw_pairs=raw_pairs,
        deckard_fragments_csv=args.deckard_fragments,
        max_lex_sim=args.max_lex_sim,
        max_size_ratio=args.max_size_ratio,
        allow_mismatched_return=args.allow_mismatched_return,
        allow_same_override=args.allow_same_override,
    )

    config: dict[str, Any] = {
        "repo_root": str(repo_root.resolve()),
        "deckard_fragments": str(args.deckard_fragments.resolve()),
        "out_dir": str(out_dir.resolve()),
        "model_name": args.model_name,
        "encode_mode": encode_mode,
        "min_effective_lines": args.min_effective_lines,
        "max_effective_lines": args.max_effective_lines,
        "max_size_ratio": args.max_size_ratio,
        "exclude_boilerplate": args.exclude_boilerplate,
        "include_constructors": args.include_constructors,
        "allow_same_override": args.allow_same_override,
        "allow_mismatched_return": args.allow_mismatched_return,
        "batch_size": args.batch_size,
        "max_length": args.max_length,
        "center_embeddings": center_embeddings,
        "top_k": args.top_k,
        "min_sem_sim": args.min_sem_sim,
        "max_lex_sim": args.max_lex_sim,
        "force_recompute": args.force_recompute,
        "sample_top_n": args.sample_top_n,
        "export_stage1_jsonl": (
            str(args.export_stage1_jsonl) if args.export_stage1_jsonl is not None else None
        ),
        "max_export_pairs": args.max_export_pairs,
        "device": device_label,
        "used_embedding_cache": used_cache,
    }

    summary = build_type4_summary(
        extraction_stats=extraction_stats,
        validation_stats=validation_stats,
        final_pairs=final_pairs,
        config=config,
    )
    if args.export_stage1_jsonl is not None:
        summary["stage1_export"] = export_stage1_pool_jsonl(
            final_pairs=final_pairs,
            file_cache=file_cache,
            jsonl_path=args.export_stage1_jsonl,
            max_export_pairs=args.max_export_pairs,
        )

    output_paths = export_type4_outputs(
        final_pairs=final_pairs,
        summary=summary,
        file_cache=file_cache,
        out_dir=out_dir,
        sample_top_n=args.sample_top_n,
    )
    print_type4_report(summary, output_paths)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
