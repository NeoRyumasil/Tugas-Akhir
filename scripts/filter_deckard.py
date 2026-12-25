#!/usr/bin/env python3
"""Filter raw Deckard code clone output into clean method-level clone candidates.

Applies a 5-stage filtering and deduplication pipeline using tree-sitter-java
AST parsing, reuses path remapping / Java tokenization / Type-1/2/3
classification logic from `analyze_deckard.py`, and exports JDeodorant-ready
Deckard output alongside detailed CSV and JSON funnel reports.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

# Ensure sibling module `analyze_deckard` can be imported regardless of CWD.
_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from analyze_deckard import (  # noqa: E402
    CLONE_TYPES,
    DECKARD_FRAGMENT_RE,
    DEFAULT_OUT_DIR,
    DEFAULT_REPO_ROOT,
    MAX_ERROR_SAMPLES,
    NODE_KIND_RE,
    NUM_NODE_RE,
    NVARS_RE,
    TBID_RE,
    TEID_RE,
    Diagnostics,
    FileCache,
    Fragment,
    TokenCache,
    TokenPair,
    classify_pair,
    extract_fragment_tokens,
    format_display_path,
    load_java_file,
    resolve_default_input,
    resolve_java_path,
)

# ---------------------------------------------------------------------------
# Constants & Patterns
# ---------------------------------------------------------------------------

DEFAULT_MIN_EFFECTIVE_LINES = 6
DEFAULT_OVERLAP_THRESHOLD = 0.8
INTER_GROUP_MATCH_RATIO = 0.8

SCOPES: tuple[str, str, str] = ("same_class", "same_package", "cross_package")

BOILERPLATE_METHOD_NAMES: frozenset[str] = frozenset(
    {"equals", "hashCode", "toString", "clone"}
)
GETTER_SETTER_NAME_RE = re.compile(r"^(?:get|set|is)[A-Z_]")
BOILERPLATE_GETTER_SETTER_MAX_EFF_LINES = 3

METHOD_NODE_TYPES: frozenset[str] = frozenset({"method_declaration"})
CONSTRUCTOR_NODE_TYPES: frozenset[str] = frozenset(
    {"constructor_declaration", "compact_constructor_declaration"}
)

REWRITE_FILE_LINE_RE = re.compile(
    r"^(?P<before>.*?\bFILE\s+)(?P<file>.+?)(?P<after>\s+LINE:-?\d+:-?\d+.*)$"
)


# ---------------------------------------------------------------------------
# Data Models
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class RawFragmentRecord:
    """Pairs a parsed `Fragment` with its exact original Deckard output line."""

    fragment: Fragment
    raw_line: str


@dataclass
class RawCloneGroup:
    """Raw Deckard clone group with its 1-based original group ID."""

    original_group_id: int
    records: list[RawFragmentRecord]


@dataclass(frozen=True)
class MethodInfo:
    """Metadata for a Java method or constructor extracted via tree-sitter AST."""

    method_name: str
    start_line: int  # 1-based inclusive
    end_line: int  # 1-based inclusive
    is_constructor: bool
    is_boilerplate: bool
    body_effective_lines: int


@dataclass
class JavaFileInfo:
    """Cached per-file AST and effective-line metadata."""

    package_name: str
    methods: list[MethodInfo]
    effective_prefix: list[int]  # len == total_lines + 1; O(1) range sum
    total_lines: int


@dataclass
class FilteredFragment:
    """A fragment that survived AST containment and carries enriched metadata."""

    fragment: Fragment
    raw_line: str
    resolved_path: Path
    file_rel_path: str
    package_name: str
    method_name: str
    is_constructor: bool
    is_boilerplate: bool
    effective_lines: int

    @property
    def start_line(self) -> int:
        return self.fragment.start_line

    @property
    def end_line(self) -> int:
        return self.fragment.start_line + self.fragment.line_length - 1

    @property
    def line_length(self) -> int:
        return self.fragment.line_length

    @property
    def dist(self) -> float:
        return self.fragment.dist


@dataclass
class FilteredGroup:
    """A clone group progressing through the filtering stages."""

    original_group_id: int
    fragments: list[FilteredFragment]


@dataclass(frozen=True)
class FinalGroupRecord:
    """Classified and scope-tagged clone group produced by Stage 5."""

    filtered_group_id: int
    original_group_id: int
    clone_type: str
    scope: str
    num_fragments: int
    num_pairs: int
    type1_pairs: int
    type2_pairs: int
    type3_pairs: int
    min_eff_lines: int
    avg_eff_lines: float
    max_eff_lines: int
    has_boilerplate: bool
    max_dist: float
    methods_summary: str
    files_summary: str
    fragments: tuple[FilteredFragment, ...]


@dataclass
class FunnelStageMetric:
    """Group and fragment counts captured after a single pipeline stage."""

    stage_id: str
    stage_name: str
    groups: int
    fragments: int


@dataclass
class FilterCounters:
    """Detailed counters explaining why fragments/groups were dropped."""

    filtered_non_method_fragments: int = 0
    filtered_constructor_fragments: int = 0
    filtered_short_fragments: int = 0
    filtered_boilerplate_fragments: int = 0
    filtered_intra_group_overlap_fragments: int = 0
    filtered_inter_group_subsumed_groups: int = 0
    filtered_inter_group_subsumed_fragments: int = 0
    groups_dropped_stage1_lt2: int = 0
    groups_dropped_stage2_lt2: int = 0
    groups_dropped_stage3_lt2: int = 0
    ast_parse_errors: int = 0
    ast_parse_error_samples: list[str] = field(default_factory=list)

    def record_ast_error(self, path_label: str, error: Exception) -> None:
        self.ast_parse_errors += 1
        if len(self.ast_parse_error_samples) < MAX_ERROR_SAMPLES:
            self.ast_parse_error_samples.append(f"{path_label}: {error}")


# ---------------------------------------------------------------------------
# Effective Line Computation (Lexical, Comment-Aware)
# ---------------------------------------------------------------------------


def compute_effective_line_mask(lines: list[str]) -> list[bool]:
    """Return a boolean mask indicating which lines contain effective Java code.

    Ignores blank lines and lines that only contain comments (`//`, `/* ... */`,
    multi-line block comments, Javadoc `*` lines, and `*/`), while respecting
    string and character literals so comment tokens inside quotes are kept.
    """
    mask: list[bool] = []
    in_block_comment = False

    for line in lines:
        n = len(line)
        i = 0
        has_code = False
        in_string = False
        in_char = False

        while i < n:
            ch = line[i]
            nxt = line[i + 1] if i + 1 < n else ""

            if in_block_comment:
                if ch == "*" and nxt == "/":
                    in_block_comment = False
                    i += 2
                else:
                    i += 1
                continue

            if in_string:
                has_code = True
                if ch == "\\" and i + 1 < n:
                    i += 2
                elif ch == '"':
                    in_string = False
                    i += 1
                else:
                    i += 1
                continue

            if in_char:
                has_code = True
                if ch == "\\" and i + 1 < n:
                    i += 2
                elif ch == "'":
                    in_char = False
                    i += 1
                else:
                    i += 1
                continue

            if ch == "/" and nxt == "/":
                # Rest of line is a single-line comment.
                break
            if ch == "/" and nxt == "*":
                in_block_comment = True
                i += 2
                continue
            if ch == '"':
                in_string = True
                has_code = True
                i += 1
                continue
            if ch == "'":
                in_char = True
                has_code = True
                i += 1
                continue

            if not ch.isspace():
                has_code = True
            i += 1

        mask.append(has_code)

    return mask


def build_effective_prefix(mask: list[bool]) -> list[int]:
    """Build a 0-based prefix sum array for O(1) effective-line range queries."""
    prefix = [0] * (len(mask) + 1)
    running = 0
    for idx, is_eff in enumerate(mask, start=1):
        if is_eff:
            running += 1
        prefix[idx] = running
    return prefix


def count_body_effective_lines(
    lines: list[str],
    effective_mask: list[bool],
    body_start_line: int,
    body_end_line: int,
) -> int:
    """Count effective lines inside a method body, excluding bare brace lines."""
    start_idx = max(0, body_start_line - 1)
    end_idx = min(len(lines), body_end_line)
    count = 0
    for idx in range(start_idx, end_idx):
        if not effective_mask[idx]:
            continue
        stripped = lines[idx].strip()
        if stripped in ("{", "}", "{}"):
            continue
        count += 1
    return count


# ---------------------------------------------------------------------------
# Tree-sitter Java AST Parsing & Method Caching
# ---------------------------------------------------------------------------


def build_java_parser() -> Any:
    """Create a tree-sitter Java parser compatible with both new and legacy APIs."""
    try:
        from tree_sitter import Language, Parser  # type: ignore[import-not-found]
        import tree_sitter_java  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError(
            "Dependensi 'tree-sitter' dan 'tree-sitter-java' belum terpasang.\n"
            "Silakan instal dengan perintah:\n"
            "  pip install tree-sitter tree-sitter-java"
        ) from exc

    raw_lang = tree_sitter_java.language()
    try:
        # tree-sitter >= 0.22 API
        java_language = Language(raw_lang)
    except TypeError:
        # Legacy tree-sitter <= 0.21 API
        java_language = Language(raw_lang, "java")

    try:
        # tree-sitter >= 0.22 API
        return Parser(java_language)
    except TypeError:
        # Legacy API fallback
        parser = Parser()
        if hasattr(parser, "set_language"):
            parser.set_language(java_language)
        else:
            parser.language = java_language
        return parser


def _node_text(node: Any, source_bytes: bytes) -> str:
    return source_bytes[node.start_byte : node.end_byte].decode(
        "utf-8", errors="replace"
    )


def _extract_method_name(node: Any, source_bytes: bytes) -> str:
    name_node = node.child_by_field_name("name")
    if name_node is not None:
        return _node_text(name_node, source_bytes).strip()
    for child in node.children:
        if child.type == "identifier":
            return _node_text(child, source_bytes).strip()
    return "<anonymous>"


def _extract_package_name(root_node: Any, source_bytes: bytes) -> str:
    for child in root_node.children:
        if child.type == "package_declaration":
            for sub in child.children:
                if sub.type in ("scoped_identifier", "identifier"):
                    return _node_text(sub, source_bytes).strip()
    return "(default)"


def _is_boilerplate_method(
    method_name: str,
    is_constructor: bool,
    body_effective_lines: int,
) -> bool:
    if is_constructor:
        return False
    if method_name in BOILERPLATE_METHOD_NAMES:
        return True
    if (
        GETTER_SETTER_NAME_RE.match(method_name)
        and body_effective_lines <= BOILERPLATE_GETTER_SETTER_MAX_EFF_LINES
    ):
        return True
    return False


def parse_java_file_info(
    path: Path,
    parser: Any,
    file_cache: FileCache,
    java_info_cache: dict[Path, Optional[JavaFileInfo]],
    counters: FilterCounters,
) -> Optional[JavaFileInfo]:
    """Parse and cache package, methods/constructors, and effective lines for a Java file."""
    if path in java_info_cache:
        return java_info_cache[path]

    lines = load_java_file(path, file_cache)
    if lines is None:
        java_info_cache[path] = None
        return None

    effective_mask = compute_effective_line_mask(lines)
    effective_prefix = build_effective_prefix(effective_mask)
    source_bytes = "\n".join(lines).encode("utf-8", errors="replace")

    try:
        tree = parser.parse(source_bytes)
    except Exception as exc:  # pragma: no cover - defensive guard
        counters.record_ast_error(str(path), exc)
        java_info_cache[path] = None
        return None

    root = tree.root_node
    package_name = _extract_package_name(root, source_bytes)
    methods: list[MethodInfo] = []

    # Iterative DFS to avoid recursion limit issues on deeply nested Java files.
    stack: list[Any] = [root]
    while stack:
        node = stack.pop()
        node_type = node.type

        if node_type in METHOD_NODE_TYPES or node_type in CONSTRUCTOR_NODE_TYPES:
            is_constructor = node_type in CONSTRUCTOR_NODE_TYPES
            method_name = _extract_method_name(node, source_bytes)
            start_line = int(node.start_point[0]) + 1
            end_line = int(node.end_point[0]) + 1

            body_node = node.child_by_field_name("body")
            if body_node is not None:
                body_start = int(body_node.start_point[0]) + 1
                body_end = int(body_node.end_point[0]) + 1
                body_eff = count_body_effective_lines(
                    lines, effective_mask, body_start, body_end
                )
            else:
                # Abstract / interface method without body
                body_eff = 0

            is_boilerplate = _is_boilerplate_method(
                method_name=method_name,
                is_constructor=is_constructor,
                body_effective_lines=body_eff,
            )

            methods.append(
                MethodInfo(
                    method_name=method_name,
                    start_line=start_line,
                    end_line=end_line,
                    is_constructor=is_constructor,
                    is_boilerplate=is_boilerplate,
                    body_effective_lines=body_eff,
                )
            )

        # Continue traversing children so methods inside inner/anonymous classes are captured.
        if node.children:
            stack.extend(reversed(node.children))

    info = JavaFileInfo(
        package_name=package_name,
        methods=methods,
        effective_prefix=effective_prefix,
        total_lines=len(lines),
    )
    java_info_cache[path] = info
    return info


def find_enclosing_method(
    methods: list[MethodInfo],
    frag_start: int,
    frag_end: int,
) -> Optional[MethodInfo]:
    """Return the innermost method/constructor fully containing `[frag_start, frag_end]`."""
    best: Optional[MethodInfo] = None
    best_span: Optional[int] = None

    for method in methods:
        if method.start_line <= frag_start and frag_end <= method.end_line:
            span = method.end_line - method.start_line
            if best is None or best_span is None or span < best_span:
                best = method
                best_span = span

    return best


# ---------------------------------------------------------------------------
# Stage 0: Raw Deckard File Parsing (Preserving Original Lines)
# ---------------------------------------------------------------------------


def _extract_optional_int(pattern: re.Pattern[str], text: str) -> Optional[int]:
    match = pattern.search(text)
    return int(match.group(1)) if match else None


def parse_raw_deckard_file(
    input_path: Path,
    repo_root: Path,
    diagnostics: Diagnostics,
) -> list[RawCloneGroup]:
    """Parse raw Deckard clone groups while retaining original fragment lines verbatim."""
    groups: list[RawCloneGroup] = []
    current_records: list[RawFragmentRecord] = []
    block_has_lines = False
    next_group_id = 1

    def finalize_block() -> None:
        nonlocal current_records, block_has_lines, next_group_id
        if not block_has_lines:
            return
        if len(current_records) == 0:
            diagnostics.skipped_empty_groups += 1
        elif len(current_records) == 1:
            diagnostics.skipped_single_fragment_groups += 1
        else:
            groups.append(
                RawCloneGroup(
                    original_group_id=next_group_id,
                    records=current_records,
                )
            )
            next_group_id += 1
        current_records = []
        block_has_lines = False

    with input_path.open("r", encoding="utf-8", errors="replace") as fh:
        for line_no, raw_line in enumerate(fh, start=1):
            stripped = raw_line.rstrip("\r\n")
            if not stripped.strip():
                finalize_block()
                continue

            block_has_lines = True
            match = DECKARD_FRAGMENT_RE.match(stripped)
            if not match:
                diagnostics.record_unparsed_line(line_no, stripped)
                continue

            raw_file = match.group("file").strip()
            rest = match.group("rest") or ""
            fragment = Fragment(
                fragment_id=match.group("frag_id"),
                dist=float(match.group("dist")),
                raw_file=raw_file,
                start_line=int(match.group("start")),
                line_length=int(match.group("length")),
                node_kind=_extract_optional_int(NODE_KIND_RE, rest),
                num_vars=_extract_optional_int(NVARS_RE, rest),
                num_nodes=_extract_optional_int(NUM_NODE_RE, rest),
                tbid=_extract_optional_int(TBID_RE, rest),
                teid=_extract_optional_int(TEID_RE, rest),
                resolved_path=resolve_java_path(raw_file, repo_root),
                source_line_no=line_no,
            )
            current_records.append(RawFragmentRecord(fragment=fragment, raw_line=stripped))

    finalize_block()
    return groups


# ---------------------------------------------------------------------------
# Stage 1..5 Filtering Pipeline
# ---------------------------------------------------------------------------


def stage1_intra_method_containment(
    raw_groups: list[RawCloneGroup],
    repo_root: Path,
    parser: Any,
    file_cache: FileCache,
    java_info_cache: dict[Path, Optional[JavaFileInfo]],
    diagnostics: Diagnostics,
    counters: FilterCounters,
    include_constructors: bool,
) -> list[FilteredGroup]:
    """Stage 1: Retain fragments fully enclosed within a single Java method/constructor."""
    kept_groups: list[FilteredGroup] = []

    for raw_group in raw_groups:
        kept_fragments: list[FilteredFragment] = []

        for rec in raw_group.records:
            frag = rec.fragment
            resolved = frag.resolved_path
            if resolved is None:
                diagnostics.record_missing_file(frag.raw_file)
                continue

            file_info = parse_java_file_info(
                path=resolved,
                parser=parser,
                file_cache=file_cache,
                java_info_cache=java_info_cache,
                counters=counters,
            )
            if file_info is None:
                if file_cache.get(resolved) is None:
                    diagnostics.record_missing_file(str(resolved))
                continue

            start_line = frag.start_line
            end_line = frag.start_line + frag.line_length - 1
            if (
                start_line < 1
                or frag.line_length < 1
                or end_line > file_info.total_lines
            ):
                diagnostics.record_invalid_range(
                    str(resolved),
                    frag.start_line,
                    frag.line_length,
                    file_info.total_lines,
                )
                continue

            enclosing = find_enclosing_method(file_info.methods, start_line, end_line)
            if enclosing is None:
                counters.filtered_non_method_fragments += 1
                continue

            if enclosing.is_constructor and not include_constructors:
                counters.filtered_constructor_fragments += 1
                continue

            eff_lines = (
                file_info.effective_prefix[end_line]
                - file_info.effective_prefix[start_line - 1]
            )
            rel_path = format_display_path(resolved, frag.raw_file, repo_root)

            kept_fragments.append(
                FilteredFragment(
                    fragment=frag,
                    raw_line=rec.raw_line,
                    resolved_path=resolved,
                    file_rel_path=rel_path,
                    package_name=file_info.package_name,
                    method_name=enclosing.method_name,
                    is_constructor=enclosing.is_constructor,
                    is_boilerplate=enclosing.is_boilerplate,
                    effective_lines=eff_lines,
                )
            )

        if len(kept_fragments) >= 2:
            kept_groups.append(
                FilteredGroup(
                    original_group_id=raw_group.original_group_id,
                    fragments=kept_fragments,
                )
            )
        else:
            counters.groups_dropped_stage1_lt2 += 1

    return kept_groups


def stage2_effective_lines_and_boilerplate(
    groups: list[FilteredGroup],
    min_effective_lines: int,
    exclude_boilerplate: bool,
    counters: FilterCounters,
) -> list[FilteredGroup]:
    """Stage 2: Filter out short fragments and optionally boilerplate method fragments."""
    kept_groups: list[FilteredGroup] = []

    for group in groups:
        kept_fragments: list[FilteredFragment] = []
        for frag in group.fragments:
            if frag.effective_lines < min_effective_lines:
                counters.filtered_short_fragments += 1
                continue
            if exclude_boilerplate and frag.is_boilerplate:
                counters.filtered_boilerplate_fragments += 1
                continue
            kept_fragments.append(frag)

        if len(kept_fragments) >= 2:
            kept_groups.append(
                FilteredGroup(
                    original_group_id=group.original_group_id,
                    fragments=kept_fragments,
                )
            )
        else:
            counters.groups_dropped_stage2_lt2 += 1

    return kept_groups


def compute_line_overlap_ratio(
    start_a: int,
    end_a: int,
    start_b: int,
    end_b: int,
) -> float:
    """Compute `overlap_lines / min(len_a, len_b)` for two inclusive 1-based ranges."""
    overlap = min(end_a, end_b) - max(start_a, start_b) + 1
    if overlap <= 0:
        return 0.0
    len_a = end_a - start_a + 1
    len_b = end_b - start_b + 1
    denom = min(len_a, len_b)
    return overlap / denom if denom > 0 else 0.0


def stage3_intra_group_overlap_cleanup(
    groups: list[FilteredGroup],
    overlap_threshold: float,
    counters: FilterCounters,
) -> list[FilteredGroup]:
    """Stage 3: Deduplicate overlapping fragments on the same file within each group.

    Prioritizes higher `effective_lines`, then lower `dist`. Drops groups that
    fall below 2 fragments after cleanup.
    """
    kept_groups: list[FilteredGroup] = []

    for group in groups:
        ranked = sorted(
            group.fragments,
            key=lambda f: (
                -f.effective_lines,
                f.dist,
                -f.line_length,
                f.start_line,
                f.file_rel_path,
            ),
        )

        selected: list[FilteredFragment] = []
        by_file: dict[Path, list[FilteredFragment]] = defaultdict(list)

        for cand in ranked:
            same_file_kept = by_file[cand.resolved_path]
            is_overlapping = any(
                compute_line_overlap_ratio(
                    cand.start_line, cand.end_line, kept.start_line, kept.end_line
                )
                >= overlap_threshold
                for kept in same_file_kept
            )
            if is_overlapping:
                counters.filtered_intra_group_overlap_fragments += 1
                continue
            selected.append(cand)
            same_file_kept.append(cand)

        if len(selected) >= 2:
            # Restore stable, readable ordering by file path and start line.
            selected.sort(key=lambda f: (f.file_rel_path, f.start_line, f.end_line))
            kept_groups.append(
                FilteredGroup(
                    original_group_id=group.original_group_id,
                    fragments=selected,
                )
            )
        else:
            counters.groups_dropped_stage3_lt2 += 1

    return kept_groups


def stage4_inter_group_deduplication(
    groups: list[FilteredGroup],
    overlap_threshold: float,
    counters: FilterCounters,
    group_match_ratio: float = INTER_GROUP_MATCH_RATIO,
) -> list[FilteredGroup]:
    """Stage 4: Remove sliding-window / subsumed duplicate groups across clusters.

    Sorts groups by largest fragment count, then largest mean `effective_lines`.
    A candidate group is subsumed if at least `group_match_ratio` (default 80%)
    of its fragments match a same-file fragment in an already-accepted group with
    line overlap ratio `>= overlap_threshold`.
    """
    ranked_groups = sorted(
        groups,
        key=lambda g: (
            -len(g.fragments),
            -statistics.fmean(f.effective_lines for f in g.fragments),
            g.original_group_id,
        ),
    )

    accepted_groups: list[FilteredGroup] = []
    # For each accepted group index: mapping Path -> list[(start_line, end_line)]
    accepted_by_file_ranges: list[dict[Path, list[tuple[int, int]]]] = []
    # Inverted index: Path -> set[accepted_group_idx]
    file_to_accepted_indices: dict[Path, set[int]] = defaultdict(set)

    for cand in ranked_groups:
        n_frags = len(cand.fragments)
        # Count how many fragments of `cand` share a file with each accepted group.
        shared_file_hits: Counter[int] = Counter()
        for frag in cand.fragments:
            for acc_idx in file_to_accepted_indices.get(frag.resolved_path, ()):
                shared_file_hits[acc_idx] += 1

        is_subsumed = False
        for acc_idx, hit_count in shared_file_hits.most_common():
            if (hit_count / n_frags) < group_match_ratio:
                break

            acc_ranges = accepted_by_file_ranges[acc_idx]
            matched_frags = 0
            for frag in cand.fragments:
                ranges = acc_ranges.get(frag.resolved_path)
                if not ranges:
                    continue
                if any(
                    compute_line_overlap_ratio(
                        frag.start_line, frag.end_line, a_start, a_end
                    )
                    >= overlap_threshold
                    for a_start, a_end in ranges
                ):
                    matched_frags += 1

            if (matched_frags / n_frags) >= group_match_ratio:
                is_subsumed = True
                break

        if is_subsumed:
            counters.filtered_inter_group_subsumed_groups += 1
            counters.filtered_inter_group_subsumed_fragments += n_frags
            continue

        new_idx = len(accepted_groups)
        accepted_groups.append(cand)
        ranges_map: dict[Path, list[tuple[int, int]]] = defaultdict(list)
        for frag in cand.fragments:
            ranges_map[frag.resolved_path].append((frag.start_line, frag.end_line))
            file_to_accepted_indices[frag.resolved_path].add(new_idx)
        accepted_by_file_ranges.append(ranges_map)

    return accepted_groups


def _dedup_preserve_order(items: list[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            ordered.append(item)
    return ordered


def determine_group_scope(fragments: list[FilteredFragment]) -> str:
    """Classify spatial scope of a clone group (`same_class`, `same_package`, `cross_package`)."""
    unique_files = {frag.file_rel_path for frag in fragments}
    if len(unique_files) == 1:
        return "same_class"
    unique_packages = {frag.package_name for frag in fragments}
    if len(unique_packages) == 1:
        return "same_package"
    return "cross_package"


def stage5_classify_and_tag(
    groups: list[FilteredGroup],
    file_cache: FileCache,
    token_cache: TokenCache,
    diagnostics: Diagnostics,
    strict_type2: bool,
) -> list[FinalGroupRecord]:
    """Stage 5: Classify final clone groups/pairs into Type-1/2/3 and tag scope."""
    final_records: list[FinalGroupRecord] = []

    for filtered_group_id, group in enumerate(groups, start=1):
        fragment_tokens: list[TokenPair] = [
            extract_fragment_tokens(
                fragment=frag.fragment,
                file_cache=file_cache,
                token_cache=token_cache,
                diagnostics=diagnostics,
                strict_type2=strict_type2,
            )
            for frag in group.fragments
        ]

        type1_pairs = 0
        type2_pairs = 0
        type3_pairs = 0
        for tokens_a, tokens_b in itertools.combinations(fragment_tokens, 2):
            pair_type = classify_pair(tokens_a, tokens_b)
            if pair_type == "Type-1":
                type1_pairs += 1
            elif pair_type == "Type-2":
                type2_pairs += 1
            else:
                type3_pairs += 1

        num_pairs = type1_pairs + type2_pairs + type3_pairs
        if type3_pairs > 0:
            clone_type = "Type-3"
        elif type2_pairs > 0:
            clone_type = "Type-2"
        else:
            clone_type = "Type-1"

        eff_lengths = [frag.effective_lines for frag in group.fragments]
        scope = determine_group_scope(group.fragments)
        has_boilerplate = any(frag.is_boilerplate for frag in group.fragments)
        max_dist = max(frag.dist for frag in group.fragments)

        methods_summary = "; ".join(
            _dedup_preserve_order([frag.method_name for frag in group.fragments])
        )
        files_summary = "; ".join(
            _dedup_preserve_order([frag.file_rel_path for frag in group.fragments])
        )

        final_records.append(
            FinalGroupRecord(
                filtered_group_id=filtered_group_id,
                original_group_id=group.original_group_id,
                clone_type=clone_type,
                scope=scope,
                num_fragments=len(group.fragments),
                num_pairs=num_pairs,
                type1_pairs=type1_pairs,
                type2_pairs=type2_pairs,
                type3_pairs=type3_pairs,
                min_eff_lines=min(eff_lengths),
                avg_eff_lines=statistics.fmean(eff_lengths),
                max_eff_lines=max(eff_lengths),
                has_boilerplate=has_boilerplate,
                max_dist=max_dist,
                methods_summary=methods_summary,
                files_summary=files_summary,
                fragments=tuple(group.fragments),
            )
        )

    return final_records


# ---------------------------------------------------------------------------
# JDeodorant Path Rewriting & Result Export
# ---------------------------------------------------------------------------


def rewrite_deckard_line(
    raw_line: str,
    file_rel_path: str,
    rewrite_path_prefix: Optional[str],
) -> str:
    """Optionally rewrite the `FILE <path>` portion of a Deckard fragment line.

    Uses backslash separators if `rewrite_path_prefix` contains `\\`, otherwise
    forward slashes, while preserving all surrounding Deckard fields verbatim.
    """
    if not rewrite_path_prefix:
        return raw_line

    match = REWRITE_FILE_LINE_RE.match(raw_line)
    if not match:
        return raw_line

    use_backslash = "\\" in rewrite_path_prefix and "/" not in rewrite_path_prefix
    sep = "\\" if use_backslash else "/"
    clean_prefix = rewrite_path_prefix.rstrip("/\\")
    rel_formatted = file_rel_path.replace("/", sep).lstrip("/\\")
    new_path = f"{clean_prefix}{sep}{rel_formatted}"
    return f"{match.group('before')}{new_path}{match.group('after')}"


def _pct(part: int, total: int) -> float:
    return round((part / total) * 100.0, 2) if total > 0 else 0.0


def _reduction_pct(current: int, baseline: int) -> float:
    if baseline <= 0:
        return 0.0
    return round(((baseline - current) / baseline) * 100.0, 2)


def build_funnel_summary(
    funnel: list[FunnelStageMetric],
    final_groups: list[FinalGroupRecord],
    diagnostics: Diagnostics,
    counters: FilterCounters,
    config: dict[str, Any],
) -> dict[str, Any]:
    """Assemble the complete JSON summary covering funnel metrics, distributions, and diagnostics."""
    raw_groups = funnel[0].groups if funnel else 0
    raw_fragments = funnel[0].fragments if funnel else 0

    funnel_entries: list[dict[str, Any]] = []
    prev_groups = raw_groups
    prev_fragments = raw_fragments
    for idx, stage in enumerate(funnel):
        groups_removed = 0 if idx == 0 else prev_groups - stage.groups
        frags_removed = 0 if idx == 0 else prev_fragments - stage.fragments
        funnel_entries.append(
            {
                "stage_id": stage.stage_id,
                "stage_name": stage.stage_name,
                "groups": stage.groups,
                "fragments": stage.fragments,
                "groups_removed_from_prev": groups_removed,
                "fragments_removed_from_prev": frags_removed,
                "groups_reduction_from_raw_pct": _reduction_pct(
                    stage.groups, raw_groups
                ),
                "fragments_reduction_from_raw_pct": _reduction_pct(
                    stage.fragments, raw_fragments
                ),
            }
        )
        prev_groups = stage.groups
        prev_fragments = stage.fragments

    total_groups = len(final_groups)
    total_fragments = sum(g.num_fragments for g in final_groups)
    total_pairs = sum(g.num_pairs for g in final_groups)
    unique_files = {
        frag.file_rel_path for g in final_groups for frag in g.fragments
    }
    unique_packages = {
        frag.package_name for g in final_groups for frag in g.fragments
    }

    group_type_counts: Counter[str] = Counter(g.clone_type for g in final_groups)
    pair_type_counts: dict[str, int] = {
        "Type-1": sum(g.type1_pairs for g in final_groups),
        "Type-2": sum(g.type2_pairs for g in final_groups),
        "Type-3": sum(g.type3_pairs for g in final_groups),
    }
    scope_counts: Counter[str] = Counter(g.scope for g in final_groups)

    groups_with_boilerplate = sum(1 for g in final_groups if g.has_boilerplate)
    boilerplate_fragments = sum(
        1 for g in final_groups for frag in g.fragments if frag.is_boilerplate
    )

    eff_lengths = [
        frag.effective_lines for g in final_groups for frag in g.fragments
    ]
    if eff_lengths:
        eff_line_stats: dict[str, Optional[float]] = {
            "min": min(eff_lengths),
            "median": round(float(statistics.median(eff_lengths)), 2),
            "mean": round(float(statistics.fmean(eff_lengths)), 2),
            "max": max(eff_lengths),
        }
    else:
        eff_line_stats = {"min": None, "median": None, "mean": None, "max": None}

    return {
        "config": config,
        "funnel": funnel_entries,
        "filter_breakdown": {
            "filtered_non_method_fragments": counters.filtered_non_method_fragments,
            "filtered_constructor_fragments": counters.filtered_constructor_fragments,
            "filtered_short_fragments": counters.filtered_short_fragments,
            "filtered_boilerplate_fragments": counters.filtered_boilerplate_fragments,
            "filtered_intra_group_overlap_fragments": counters.filtered_intra_group_overlap_fragments,
            "filtered_inter_group_subsumed_groups": counters.filtered_inter_group_subsumed_groups,
            "filtered_inter_group_subsumed_fragments": counters.filtered_inter_group_subsumed_fragments,
            "groups_dropped_stage1_lt2": counters.groups_dropped_stage1_lt2,
            "groups_dropped_stage2_lt2": counters.groups_dropped_stage2_lt2,
            "groups_dropped_stage3_lt2": counters.groups_dropped_stage3_lt2,
        },
        "final_totals": {
            "clone_groups": total_groups,
            "clone_fragments": total_fragments,
            "clone_pairs": total_pairs,
            "unique_java_files": len(unique_files),
            "unique_packages": len(unique_packages),
            "groups_with_boilerplate": groups_with_boilerplate,
            "groups_with_boilerplate_pct": _pct(groups_with_boilerplate, total_groups),
            "boilerplate_fragments": boilerplate_fragments,
            "boilerplate_fragments_pct": _pct(boilerplate_fragments, total_fragments),
        },
        "final_group_distribution": {
            ctype: {
                "count": group_type_counts.get(ctype, 0),
                "percentage": _pct(group_type_counts.get(ctype, 0), total_groups),
            }
            for ctype in CLONE_TYPES
        },
        "final_pair_distribution": {
            ctype: {
                "count": pair_type_counts[ctype],
                "percentage": _pct(pair_type_counts[ctype], total_pairs),
            }
            for ctype in CLONE_TYPES
        },
        "final_scope_distribution": {
            scope: {
                "count": scope_counts.get(scope, 0),
                "percentage": _pct(scope_counts.get(scope, 0), total_groups),
            }
            for scope in SCOPES
        },
        "final_effective_line_stats": eff_line_stats,
        "diagnostics": {
            "missing_files": diagnostics.missing_files,
            "unique_missing_files": len(diagnostics.unique_missing_paths),
            "invalid_ranges": diagnostics.invalid_ranges,
            "skipped_empty_groups": diagnostics.skipped_empty_groups,
            "skipped_single_fragment_groups": diagnostics.skipped_single_fragment_groups,
            "unparsed_lines": diagnostics.unparsed_lines,
            "empty_token_fragments": diagnostics.empty_token_fragments,
            "ast_parse_errors": counters.ast_parse_errors,
            "missing_file_samples": diagnostics.missing_file_samples,
            "invalid_range_samples": diagnostics.invalid_range_samples,
            "unparsed_line_samples": diagnostics.unparsed_line_samples,
            "ast_parse_error_samples": counters.ast_parse_error_samples,
        },
    }


def export_filtered_outputs(
    final_groups: list[FinalGroupRecord],
    summary: dict[str, Any],
    out_dir: Path,
    rewrite_path_prefix: Optional[str],
) -> dict[str, Path]:
    """Export JDeodorant `.txt`, group CSV, fragment CSV, and funnel JSON."""
    out_dir.mkdir(parents=True, exist_ok=True)

    jdeodorant_path = out_dir / "deckard_filtered_jdeodorant.txt"
    groups_csv_path = out_dir / "filtered_deckard_groups.csv"
    fragments_csv_path = out_dir / "filtered_deckard_fragments.csv"
    summary_json_path = out_dir / "filtering_funnel_summary.json"

    # 1. Deckard-format file for JDeodorant import (blank-line separated groups)
    with jdeodorant_path.open("w", encoding="utf-8", newline="\n") as fh:
        for idx, group in enumerate(final_groups):
            if idx > 0:
                fh.write("\n")
            for frag in group.fragments:
                line = rewrite_deckard_line(
                    frag.raw_line, frag.file_rel_path, rewrite_path_prefix
                )
                fh.write(line + "\n")

    # 2. Group-level CSV
    group_fields = [
        "filtered_group_id",
        "original_group_id",
        "clone_type",
        "scope",
        "num_fragments",
        "num_pairs",
        "min_eff_lines",
        "avg_eff_lines",
        "max_eff_lines",
        "has_boilerplate",
        "max_dist",
        "methods_summary",
        "files_summary",
    ]
    with groups_csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=group_fields)
        writer.writeheader()
        for group in final_groups:
            writer.writerow(
                {
                    "filtered_group_id": group.filtered_group_id,
                    "original_group_id": group.original_group_id,
                    "clone_type": group.clone_type,
                    "scope": group.scope,
                    "num_fragments": group.num_fragments,
                    "num_pairs": group.num_pairs,
                    "min_eff_lines": group.min_eff_lines,
                    "avg_eff_lines": f"{group.avg_eff_lines:.2f}",
                    "max_eff_lines": group.max_eff_lines,
                    "has_boilerplate": group.has_boilerplate,
                    "max_dist": group.max_dist,
                    "methods_summary": group.methods_summary,
                    "files_summary": group.files_summary,
                }
            )

    # 3. Fragment-level CSV
    fragment_fields = [
        "filtered_group_id",
        "file_rel_path",
        "package_name",
        "method_name",
        "start_line",
        "length",
        "effective_lines",
        "is_boilerplate",
        "dist",
    ]
    with fragments_csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fragment_fields)
        writer.writeheader()
        for group in final_groups:
            for frag in group.fragments:
                writer.writerow(
                    {
                        "filtered_group_id": group.filtered_group_id,
                        "file_rel_path": frag.file_rel_path,
                        "package_name": frag.package_name,
                        "method_name": frag.method_name,
                        "start_line": frag.start_line,
                        "length": frag.line_length,
                        "effective_lines": frag.effective_lines,
                        "is_boilerplate": frag.is_boilerplate,
                        "dist": frag.dist,
                    }
                )

    # 4. Funnel & distribution JSON
    with summary_json_path.open("w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)

    return {
        "jdeodorant_txt": jdeodorant_path,
        "groups_csv": groups_csv_path,
        "fragments_csv": fragments_csv_path,
        "summary_json": summary_json_path,
    }


def print_funnel_report(
    summary: dict[str, Any],
    output_paths: dict[str, Path],
) -> None:
    """Print a structured terminal report with funnel table and final distributions."""
    cfg = summary["config"]
    funnel = summary["funnel"]
    breakdown = summary["filter_breakdown"]
    totals = summary["final_totals"]
    group_dist = summary["final_group_distribution"]
    pair_dist = summary["final_pair_distribution"]
    scope_dist = summary["final_scope_distribution"]
    eff_stats = summary["final_effective_line_stats"]
    diag = summary["diagnostics"]

    sep = "=" * 84
    sub = "-" * 84

    print(sep)
    print("RINGKASAN FILTERING PIPELINE DECKARD -> KANDIDAT JDEODORANT")
    print(sep)
    print(f"Input Deckard         : {cfg['input']}")
    print(f"Repo Root             : {cfg['repo_root']}")
    print(f"Min Effective Lines   : {cfg['min_effective_lines']}")
    print(f"Overlap Threshold     : {cfg['overlap_threshold']}")
    print(f"Include Constructors  : {cfg['include_constructors']}")
    print(f"Exclude Boilerplate   : {cfg['exclude_boilerplate']}")
    print(f"Mode Type-2           : {cfg['type2_mode']}")
    if cfg["rewrite_path_prefix"]:
        print(f"Rewrite Path Prefix   : {cfg['rewrite_path_prefix']}")

    print(sub)
    print("FILTERING FUNNEL (Stage 0 -> Stage 5):")
    print(
        f"  {'Stage':<36} {'Groups':>10} {'Red.G%':>8} "
        f"{'Fragments':>11} {'Red.F%':>8}"
    )
    print("  " + "-" * 77)
    for row in funnel:
        label = f"{row['stage_id']} - {row['stage_name']}"
        print(
            f"  {label:<36} {row['groups']:>10,} "
            f"{row['groups_reduction_from_raw_pct']:>7.2f}% "
            f"{row['fragments']:>11,} "
            f"{row['fragments_reduction_from_raw_pct']:>7.2f}%"
        )

    print(sub)
    print("Rincian Item Terfilter:")
    print(f"  Non-method / lintas method (Stage 1)  : {breakdown['filtered_non_method_fragments']:,} fragmen")
    print(f"  Constructor terfilter (Stage 1)       : {breakdown['filtered_constructor_fragments']:,} fragmen")
    print(f"  Pendek < min-eff-lines (Stage 2)      : {breakdown['filtered_short_fragments']:,} fragmen")
    print(f"  Boilerplate dibuang (Stage 2)         : {breakdown['filtered_boilerplate_fragments']:,} fragmen")
    print(f"  Intra-group overlap (Stage 3)         : {breakdown['filtered_intra_group_overlap_fragments']:,} fragmen")
    print(
        f"  Inter-group subsumed (Stage 4)        : "
        f"{breakdown['filtered_inter_group_subsumed_groups']:,} grup "
        f"({breakdown['filtered_inter_group_subsumed_fragments']:,} fragmen)"
    )

    print(sub)
    print("Hasil Akhir (Stage 5):")
    print(f"  Total Clone Groups Final   : {totals['clone_groups']:,}")
    print(f"  Total Clone Fragments      : {totals['clone_fragments']:,}")
    print(f"  Total Clone Pairs          : {totals['clone_pairs']:,}")
    print(f"  File Java Unik             : {totals['unique_java_files']:,}")
    print(f"  Package Java Unik          : {totals['unique_packages']:,}")
    print(
        f"  Grup Mengandung Boilerplate: {totals['groups_with_boilerplate']:,} "
        f"({totals['groups_with_boilerplate_pct']:.2f}%)"
    )
    if eff_stats["min"] is not None:
        print(
            f"  Baris Efektif Fragmen      : min={eff_stats['min']:,} | "
            f"median={eff_stats['median']:.2f} | mean={eff_stats['mean']:.2f} | "
            f"max={eff_stats['max']:,}"
        )

    print("\nDistribusi Clone Type (Level Group):")
    for ctype in CLONE_TYPES:
        entry = group_dist[ctype]
        print(f"  {ctype:<14}: {entry['count']:>10,} ({entry['percentage']:>6.2f}%)")

    print("\nDistribusi Clone Type (Level Pair):")
    for ctype in CLONE_TYPES:
        entry = pair_dist[ctype]
        print(f"  {ctype:<14}: {entry['count']:>10,} ({entry['percentage']:>6.2f}%)")

    print("\nDistribusi Scope Lokasi (Level Group):")
    for scope in SCOPES:
        entry = scope_dist[scope]
        print(f"  {scope:<14}: {entry['count']:>10,} ({entry['percentage']:>6.2f}%)")

    print(sub)
    print("Diagnostik:")
    print(
        f"  missing_files={diag['missing_files']:,} (unik={diag['unique_missing_files']:,}) | "
        f"invalid_ranges={diag['invalid_ranges']:,} | "
        f"skipped_single_groups={diag['skipped_single_fragment_groups']:,} | "
        f"ast_errors={diag['ast_parse_errors']:,}"
    )

    print(sub)
    print("File Output:")
    print(f"  JDeodorant TXT : {output_paths['jdeodorant_txt']}")
    print(f"  Groups CSV     : {output_paths['groups_csv']}")
    print(f"  Fragments CSV  : {output_paths['fragments_csv']}")
    print(f"  Summary JSON   : {output_paths['summary_json']}")
    print(sep)


# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------


def build_arg_parser() -> argparse.ArgumentParser:
    """Create and configure CLI argument parser for Deckard clone filtering."""
    parser = argparse.ArgumentParser(
        description=(
            "Filter raw Deckard clone detection output into clean method-level, "
            "overlap-free clone candidates ready for JDeodorant import."
        )
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=None,
        help=(
            "Path file output mentah Deckard. Default otomatis mencari "
            "hasil_deteksi/deckard_jfreechart_50_2_095.txt lalu fallback ke "
            "hasil_deteksi/deckard_jreechart_50_2_095.txt."
        ),
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=DEFAULT_REPO_ROOT,
        help=f"Path lokal repositori JFreeChart (default: {DEFAULT_REPO_ROOT}).",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help=f"Folder output hasil filtering (default: {DEFAULT_OUT_DIR}).",
    )
    parser.add_argument(
        "--min-effective-lines",
        type=int,
        default=DEFAULT_MIN_EFFECTIVE_LINES,
        help=(
            "Minimum baris kode efektif (non-kosong & non-komentar) per fragmen "
            f"(default: {DEFAULT_MIN_EFFECTIVE_LINES})."
        ),
    )
    parser.add_argument(
        "--overlap-threshold",
        type=float,
        default=DEFAULT_OVERLAP_THRESHOLD,
        help=(
            "Ambang rasio overlap baris untuk deduplikasi fragmen dan grup "
            f"(default: {DEFAULT_OVERLAP_THRESHOLD})."
        ),
    )
    parser.add_argument(
        "--include-constructors",
        action="store_true",
        help=(
            "Ikut pertahankan fragmen yang berada di dalam constructor_declaration "
            "(default: hanya method_declaration)."
        ),
    )
    parser.add_argument(
        "--exclude-boilerplate",
        action="store_true",
        help=(
            "Buang fragmen di metode boilerplate (equals, hashCode, toString, clone, "
            "atau getter/setter <= 3 baris efektif). Jika tidak aktif, fragmen tetap "
            "dipertahankan dan ditandai dengan has_boilerplate=True/False."
        ),
    )
    parser.add_argument(
        "--strict-type2",
        action="store_true",
        help=(
            "Aktifkan consistent identifier renaming (ID_0, ID_1, ...) "
            "untuk klasifikasi Type-2."
        ),
    )
    parser.add_argument(
        "--rewrite-path-prefix",
        type=str,
        default=None,
        help=(
            "Opsional: ganti prefix path pada kolom FILE di "
            "deckard_filtered_jdeodorant.txt (misalnya untuk Eclipse Windows: "
            r'"E:\Github\Tugas Akhir\JFreeChart\jfreechart").'
        ),
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """CLI entry point for the 5-stage Deckard filtering pipeline."""
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if args.min_effective_lines < 1:
        print("[ERROR] --min-effective-lines harus >= 1.", file=sys.stderr)
        return 1
    if not (0.0 < args.overlap_threshold <= 1.0):
        print(
            "[ERROR] --overlap-threshold harus berada di rentang (0.0, 1.0].",
            file=sys.stderr,
        )
        return 1

    input_path: Path = args.input if args.input is not None else resolve_default_input()
    repo_root: Path = args.repo_root
    out_dir: Path = args.out_dir

    if not input_path.is_file():
        print(
            f"[ERROR] File output Deckard tidak ditemukan: {input_path}",
            file=sys.stderr,
        )
        return 1

    if not repo_root.is_dir():
        print(
            f"[ERROR] Direktori --repo-root tidak ditemukan: {repo_root}",
            file=sys.stderr,
        )
        return 1

    try:
        java_parser = build_java_parser()
    except RuntimeError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    diagnostics = Diagnostics()
    counters = FilterCounters()
    file_cache: FileCache = {}
    token_cache: TokenCache = {}
    java_info_cache: dict[Path, Optional[JavaFileInfo]] = {}

    # Stage 0: Raw Deckard groups
    raw_groups = parse_raw_deckard_file(input_path, repo_root, diagnostics)
    funnel: list[FunnelStageMetric] = [
        FunnelStageMetric(
            stage_id="Stage 0",
            stage_name="Raw Deckard",
            groups=len(raw_groups),
            fragments=sum(len(g.records) for g in raw_groups),
        )
    ]

    # Stage 1: Intra-method containment via tree-sitter-java AST
    s1_groups = stage1_intra_method_containment(
        raw_groups=raw_groups,
        repo_root=repo_root,
        parser=java_parser,
        file_cache=file_cache,
        java_info_cache=java_info_cache,
        diagnostics=diagnostics,
        counters=counters,
        include_constructors=args.include_constructors,
    )
    funnel.append(
        FunnelStageMetric(
            stage_id="Stage 1",
            stage_name="Intra-Method Containment",
            groups=len(s1_groups),
            fragments=sum(len(g.fragments) for g in s1_groups),
        )
    )

    # Stage 2: Effective line length & optional boilerplate exclusion
    s2_groups = stage2_effective_lines_and_boilerplate(
        groups=s1_groups,
        min_effective_lines=args.min_effective_lines,
        exclude_boilerplate=args.exclude_boilerplate,
        counters=counters,
    )
    funnel.append(
        FunnelStageMetric(
            stage_id="Stage 2",
            stage_name="Effective Lines & Boilerplate",
            groups=len(s2_groups),
            fragments=sum(len(g.fragments) for g in s2_groups),
        )
    )

    # Stage 3: Intra-group overlap & subsumption cleanup
    s3_groups = stage3_intra_group_overlap_cleanup(
        groups=s2_groups,
        overlap_threshold=args.overlap_threshold,
        counters=counters,
    )
    funnel.append(
        FunnelStageMetric(
            stage_id="Stage 3",
            stage_name="Intra-Group Overlap Cleanup",
            groups=len(s3_groups),
            fragments=sum(len(g.fragments) for g in s3_groups),
        )
    )

    # Stage 4: Inter-group sliding-window deduplication
    s4_groups = stage4_inter_group_deduplication(
        groups=s3_groups,
        overlap_threshold=args.overlap_threshold,
        counters=counters,
    )
    funnel.append(
        FunnelStageMetric(
            stage_id="Stage 4",
            stage_name="Inter-Group Deduplication",
            groups=len(s4_groups),
            fragments=sum(len(g.fragments) for g in s4_groups),
        )
    )

    # Stage 5: Final classification (Type-1/2/3) & scope tagging
    final_groups = stage5_classify_and_tag(
        groups=s4_groups,
        file_cache=file_cache,
        token_cache=token_cache,
        diagnostics=diagnostics,
        strict_type2=args.strict_type2,
    )
    funnel.append(
        FunnelStageMetric(
            stage_id="Stage 5",
            stage_name="Final Classified & Scoped",
            groups=len(final_groups),
            fragments=sum(g.num_fragments for g in final_groups),
        )
    )

    config: dict[str, Any] = {
        "input": str(input_path.resolve()),
        "repo_root": str(repo_root.resolve()),
        "out_dir": str(out_dir.resolve()),
        "min_effective_lines": args.min_effective_lines,
        "overlap_threshold": args.overlap_threshold,
        "inter_group_match_ratio": INTER_GROUP_MATCH_RATIO,
        "include_constructors": args.include_constructors,
        "exclude_boilerplate": args.exclude_boilerplate,
        "strict_type2": args.strict_type2,
        "type2_mode": (
            "consistent_renaming (ID_0, ID_1, ...)"
            if args.strict_type2
            else "blind_renaming (ID)"
        ),
        "rewrite_path_prefix": args.rewrite_path_prefix,
    }

    summary = build_funnel_summary(
        funnel=funnel,
        final_groups=final_groups,
        diagnostics=diagnostics,
        counters=counters,
        config=config,
    )
    output_paths = export_filtered_outputs(
        final_groups=final_groups,
        summary=summary,
        out_dir=out_dir,
        rewrite_path_prefix=args.rewrite_path_prefix,
    )
    print_funnel_report(summary, output_paths)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
