#!/usr/bin/env python3
"""Analyze, summarize, and classify Deckard code clone detection results for Java.

Parses Deckard clone cluster output files, remaps WSL/Linux source paths to a
local repository root, tokenizes Java source fragments using a regex-based lexer,
and classifies clone pairs and clone groups into Type-1, Type-2, and Type-3.

Uses only the Python 3 Standard Library.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import re
import statistics
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

# ---------------------------------------------------------------------------
# Constants & Defaults
# ---------------------------------------------------------------------------

DEFAULT_INPUT_CANDIDATES: tuple[Path, ...] = (
    Path("hasil_deteksi") / "deckard_jfreechart_50_2_095.txt",
    Path("hasil_deteksi") / "deckard_jreechart_50_2_095.txt",
)
DEFAULT_REPO_ROOT = Path(r"E:\Github\Tugas Akhir\JFreeChart\jfreechart")
DEFAULT_OUT_DIR = Path("hasil_deteksi")

MAX_ERROR_SAMPLES = 10
LONG_FRAGMENT_THRESHOLD = 100

CLONE_TYPES: tuple[str, str, str] = ("Type-1", "Type-2", "Type-3")

# Java primitive types -> normalized to "TYPE" in Type-2 representation.
JAVA_PRIMITIVE_TYPES: frozenset[str] = frozenset(
    {
        "boolean",
        "byte",
        "char",
        "double",
        "float",
        "int",
        "long",
        "short",
    }
)

# Java word literals -> normalized to "LIT" in Type-2 representation.
JAVA_WORD_LITERALS: frozenset[str] = frozenset({"true", "false", "null"})

# Java reserved keywords (excluding primitive types and word literals) -> kept verbatim.
JAVA_KEYWORDS: frozenset[str] = frozenset(
    {
        "abstract",
        "assert",
        "break",
        "case",
        "catch",
        "class",
        "const",
        "continue",
        "default",
        "do",
        "else",
        "enum",
        "extends",
        "final",
        "finally",
        "for",
        "goto",
        "if",
        "implements",
        "import",
        "instanceof",
        "interface",
        "native",
        "new",
        "package",
        "private",
        "protected",
        "public",
        "return",
        "static",
        "strictfp",
        "super",
        "switch",
        "synchronized",
        "this",
        "throw",
        "throws",
        "transient",
        "try",
        "void",
        "volatile",
        "while",
    }
)

# ---------------------------------------------------------------------------
# Compiled Regular Expressions
# ---------------------------------------------------------------------------

# Example Deckard fragment line:
# 000000074\tdist:0.0\tFILE /home/.../src/main/java/.../Foo.java LINE:67:441 NODE_KIND:0 ...
DECKARD_FRAGMENT_RE = re.compile(
    r"^\s*(?P<frag_id>\S+)\s+"
    r"dist:(?P<dist>[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)\s+"
    r"FILE\s+(?P<file>.+?)\s+"
    r"LINE:(?P<start>-?\d+):(?P<length>-?\d+)"
    r"(?P<rest>.*)$"
)

NODE_KIND_RE = re.compile(r"\bNODE_KIND:(-?\d+)\b")
NVARS_RE = re.compile(r"\bnVARs:(-?\d+)\b")
NUM_NODE_RE = re.compile(r"\bNUM_NODE:(-?\d+)\b")
TBID_RE = re.compile(r"\bTBID:(-?\d+)\b")
TEID_RE = re.compile(r"\bTEID:(-?\d+)\b")

# Anchors for robust WSL/Linux-to-local path remapping (checked in order).
PATH_ANCHOR_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"(?:^|.*/)(src/main/java/.+)$", re.IGNORECASE),
    re.compile(r"(?:^|.*/)(src/.+)$", re.IGNORECASE),
)

# Java master lexer regex (order matters: comments & literals before operators/numbers).
JAVA_TOKEN_RE = re.compile(
    r"|".join(
        (
            # Block comments & Javadoc (also safely consumes unclosed block comment at EOF)
            r"(?P<BLOCK_COMMENT>/\*[\s\S]*?(?:\*/|$))",
            # Single-line comments
            r"(?P<LINE_COMMENT>//[^\r\n]*)",
            # Whitespace & newlines (ignored)
            r"(?P<WHITESPACE>\s+)",
            # Java 15+ text blocks (placed before standard string literals)
            r'(?P<TEXT_BLOCK>"""[\s\S]*?(?:"""|$))',
            # Standard string literals with escapes
            r'(?P<STRING>"(?:\\.|[^"\\\r\n])*")',
            # Character literals with escapes
            r"(?P<CHAR>'(?:\\.|[^'\\\r\n])*')",
            # Numeric literals: hex float, hex int, binary int, decimal float/sci, decimal/octal int
            r"(?P<NUMBER>"
            r"0[xX](?:[0-9a-fA-F](?:_*[0-9a-fA-F])*\.(?:[0-9a-fA-F](?:_*[0-9a-fA-F])*)?"
            r"|\.[0-9a-fA-F](?:_*[0-9a-fA-F])*"
            r"|[0-9a-fA-F](?:_*[0-9a-fA-F])*)[pP][+-]?\d(?:_*\d)*[fFdD]?"
            r"|0[xX][0-9a-fA-F](?:_*[0-9a-fA-F])*[lL]?"
            r"|0[bB][01](?:_*[01])*[lL]?"
            r"|(?:\d(?:_*\d)*\.(?:\d(?:_*\d)*)?|\.\d(?:_*\d)*)(?:[eE][+-]?\d(?:_*\d)*)?[fFdD]?"
            r"|\d(?:_*\d)*(?:[eE][+-]?\d(?:_*\d)*[fFdD]?|[fFdD])"
            r"|\d(?:_*\d)*[lL]?"
            r")",
            # Identifiers, keywords, primitive types, and word literals
            r"(?P<IDENT>[A-Za-z_$\u00C0-\uFFFF][A-Za-z0-9_$\u00C0-\uFFFF]*)",
            # Multi-character Java operators and delimiters
            r"(?P<MULTI_OP>>>>=|<<=|>>=|>>>|\.\.\.|==|!=|<=|>=|&&|\|\||\+\+|--"
            r"|\+=|-=|\*=|/=|%=|&=|\|=|\^=|<<|>>|->|::)",
            # Single-character operators, punctuation, or any other non-whitespace symbol
            r"(?P<SYMBOL>[^\s])",
        )
    )
)

# ---------------------------------------------------------------------------
# Data Models
# ---------------------------------------------------------------------------

TokenPair = tuple[tuple[str, ...], tuple[str, ...]]
FileCache = dict[Path, Optional[list[str]]]
TokenCache = dict[tuple[Path, int, int], TokenPair]


@dataclass(frozen=True)
class Fragment:
    """Represents a single code clone fragment reported by Deckard."""

    fragment_id: str
    dist: float
    raw_file: str
    start_line: int
    line_length: int
    node_kind: Optional[int] = None
    num_vars: Optional[int] = None
    num_nodes: Optional[int] = None
    tbid: Optional[int] = None
    teid: Optional[int] = None
    resolved_path: Optional[Path] = None
    source_line_no: int = 0


@dataclass
class CloneGroup:
    """Represents a parsed Deckard clone group containing 2 or more fragments."""

    group_id: int
    fragments: list[Fragment]


@dataclass(frozen=True)
class GroupClassification:
    """Classification metrics for a single valid clone group."""

    group_id: int
    clone_type: str
    num_fragments: int
    num_pairs: int
    type1_pairs: int
    type2_pairs: int
    type3_pairs: int
    min_lines: int
    avg_lines: float
    max_lines: int
    max_dist: float
    sample_file: str


@dataclass
class Diagnostics:
    """Tracks non-fatal parsing, path resolution, and extraction issues."""

    missing_files: int = 0
    invalid_ranges: int = 0
    skipped_empty_groups: int = 0
    skipped_single_fragment_groups: int = 0
    unparsed_lines: int = 0
    empty_token_fragments: int = 0
    unique_missing_paths: set[str] = field(default_factory=set)
    missing_file_samples: list[str] = field(default_factory=list)
    invalid_range_samples: list[str] = field(default_factory=list)
    unparsed_line_samples: list[str] = field(default_factory=list)
    _missing_sample_seen: set[str] = field(default_factory=set, repr=False)
    _invalid_sample_seen: set[str] = field(default_factory=set, repr=False)

    def record_missing_file(self, path_label: str) -> None:
        self.missing_files += 1
        self.unique_missing_paths.add(path_label)
        if (
            path_label not in self._missing_sample_seen
            and len(self.missing_file_samples) < MAX_ERROR_SAMPLES
        ):
            self._missing_sample_seen.add(path_label)
            self.missing_file_samples.append(path_label)

    def record_invalid_range(
        self,
        path_label: str,
        start_line: int,
        line_length: int,
        total_lines: int,
    ) -> None:
        self.invalid_ranges += 1
        sample = (
            f"{path_label} (LINE:{start_line}:{line_length}, file_lines={total_lines})"
        )
        if (
            sample not in self._invalid_sample_seen
            and len(self.invalid_range_samples) < MAX_ERROR_SAMPLES
        ):
            self._invalid_sample_seen.add(sample)
            self.invalid_range_samples.append(sample)

    def record_unparsed_line(self, line_no: int, text: str) -> None:
        self.unparsed_lines += 1
        if len(self.unparsed_line_samples) < MAX_ERROR_SAMPLES:
            snippet = text.strip()
            if len(snippet) > 120:
                snippet = snippet[:117] + "..."
            self.unparsed_line_samples.append(f"line {line_no}: {snippet}")


# ---------------------------------------------------------------------------
# Path Resolution & File Loading
# ---------------------------------------------------------------------------


def resolve_java_path(raw_path: str, repo_root: Path) -> Optional[Path]:
    """Remap a Deckard (WSL/Linux) source path onto the local repository root.

    Extracts the relative path starting from `src/main/java/` (or fallback
    `src/`) and joins it with `repo_root` using `pathlib.Path`.

    Returns `None` if neither anchor is found and the raw path does not exist.
    """
    normalized = raw_path.strip().replace("\\", "/")
    if not normalized:
        return None

    for pattern in PATH_ANCHOR_PATTERNS:
        match = pattern.search(normalized)
        if match:
            relative_parts = [part for part in match.group(1).split("/") if part]
            return repo_root.joinpath(*relative_parts)

    candidate = Path(raw_path.strip())
    if candidate.is_file():
        return candidate
    return None


def format_display_path(resolved_path: Optional[Path], raw_file: str, repo_root: Path) -> str:
    """Format a compact POSIX-style relative path for CSV/report display."""
    if resolved_path is not None:
        try:
            return resolved_path.relative_to(repo_root).as_posix()
        except ValueError:
            return resolved_path.as_posix()
    return raw_file


def load_java_file(path: Path, file_cache: FileCache) -> Optional[list[str]]:
    """Read and cache all lines of a Java source file in memory.

    Attempts UTF-8 first, then falls back to CP1252 / Latin-1 with replacement
    to tolerate legacy non-UTF-8 characters in comments.
    """
    if path in file_cache:
        return file_cache[path]

    if not path.is_file():
        file_cache[path] = None
        return None

    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        try:
            content = path.read_text(encoding="cp1252")
        except UnicodeDecodeError:
            content = path.read_text(encoding="latin-1", errors="replace")
    except OSError:
        file_cache[path] = None
        return None

    lines = content.splitlines()
    file_cache[path] = lines
    return lines


# ---------------------------------------------------------------------------
# Deckard Output Parsing
# ---------------------------------------------------------------------------


def _extract_optional_int(pattern: re.Pattern[str], text: str) -> Optional[int]:
    match = pattern.search(text)
    return int(match.group(1)) if match else None


def _parse_fragment_line(
    line: str,
    line_no: int,
    repo_root: Path,
) -> Optional[Fragment]:
    """Parse a single Deckard fragment line into a `Fragment` instance."""
    match = DECKARD_FRAGMENT_RE.match(line)
    if not match:
        return None

    raw_file = match.group("file").strip()
    rest = match.group("rest") or ""

    return Fragment(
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


def parse_deckard_file(
    input_path: Path,
    repo_root: Path,
    diagnostics: Diagnostics,
) -> list[CloneGroup]:
    """Parse a Deckard output file into a list of valid `CloneGroup` objects.

    Clone groups are separated by one or more blank lines. Groups with fewer
    than 2 fragments (empty or single-fragment) are excluded from the returned
    list and recorded in `diagnostics`.
    """
    groups: list[CloneGroup] = []
    current_fragments: list[Fragment] = []
    block_has_lines = False
    next_group_id = 1

    def finalize_block() -> None:
        nonlocal current_fragments, block_has_lines, next_group_id
        if not block_has_lines:
            return
        if len(current_fragments) == 0:
            diagnostics.skipped_empty_groups += 1
        elif len(current_fragments) == 1:
            diagnostics.skipped_single_fragment_groups += 1
        else:
            groups.append(CloneGroup(group_id=next_group_id, fragments=current_fragments))
            next_group_id += 1
        current_fragments = []
        block_has_lines = False

    with input_path.open("r", encoding="utf-8", errors="replace") as fh:
        for line_no, raw_line in enumerate(fh, start=1):
            if not raw_line.strip():
                finalize_block()
                continue

            block_has_lines = True
            fragment = _parse_fragment_line(raw_line, line_no, repo_root)
            if fragment is None:
                diagnostics.record_unparsed_line(line_no, raw_line)
                continue
            current_fragments.append(fragment)

    finalize_block()
    return groups


# ---------------------------------------------------------------------------
# Java Tokenization & Normalization
# ---------------------------------------------------------------------------


def tokenize_java(code: str, strict_type2: bool = False) -> TokenPair:
    """Tokenize a Java code snippet into Type-1 and Type-2 token sequences.

    - `t1_tokens`: Original lexemes with all comments and whitespace stripped.
    - `t2_tokens`: Preserves Java keywords and operators/symbols; normalizes
      string/char/numeric/`true`/`false`/`null` literals to `LIT`, primitive
      types to `TYPE`, and other identifiers to `ID` (or `ID_0`, `ID_1`, ...
      by order of first appearance when `strict_type2=True`).
    """
    t1_tokens: list[str] = []
    t2_tokens: list[str] = []
    id_mapping: dict[str, str] = {}

    for match in JAVA_TOKEN_RE.finditer(code):
        kind = match.lastgroup
        if kind in ("BLOCK_COMMENT", "LINE_COMMENT", "WHITESPACE"):
            continue

        lexeme = match.group()
        t1_tokens.append(lexeme)

        if kind in ("TEXT_BLOCK", "STRING", "CHAR", "NUMBER"):
            t2_tokens.append("LIT")
        elif kind == "IDENT":
            if lexeme in JAVA_KEYWORDS:
                t2_tokens.append(lexeme)
            elif lexeme in JAVA_PRIMITIVE_TYPES:
                t2_tokens.append("TYPE")
            elif lexeme in JAVA_WORD_LITERALS:
                t2_tokens.append("LIT")
            elif strict_type2:
                mapped = id_mapping.get(lexeme)
                if mapped is None:
                    mapped = f"ID_{len(id_mapping)}"
                    id_mapping[lexeme] = mapped
                t2_tokens.append(mapped)
            else:
                t2_tokens.append("ID")
        else:
            # MULTI_OP or SYMBOL
            t2_tokens.append(lexeme)

    return tuple(t1_tokens), tuple(t2_tokens)


def extract_fragment_tokens(
    fragment: Fragment,
    file_cache: FileCache,
    token_cache: TokenCache,
    diagnostics: Diagnostics,
    strict_type2: bool = False,
) -> TokenPair:
    """Extract and cache `(t1_tokens, t2_tokens)` for a Deckard fragment.

    Handles missing files and out-of-bounds `LINE:<start>:<length>` ranges
    gracefully by logging to `diagnostics` and returning empty token tuples.
    """
    resolved = fragment.resolved_path
    if resolved is None:
        diagnostics.record_missing_file(fragment.raw_file)
        return (), ()

    cache_key = (resolved, fragment.start_line, fragment.line_length)
    cached = token_cache.get(cache_key)
    if cached is not None:
        if not cached[0]:
            # File may have been missing or range invalid on earlier lookup;
            # still reflect per-fragment missing/invalid diagnostics accurately.
            lines = load_java_file(resolved, file_cache)
            if lines is None:
                diagnostics.record_missing_file(str(resolved))
            elif (
                fragment.start_line < 1
                or fragment.line_length < 1
                or fragment.start_line > len(lines)
                or (fragment.start_line - 1 + fragment.line_length) > len(lines)
            ):
                diagnostics.record_invalid_range(
                    str(resolved),
                    fragment.start_line,
                    fragment.line_length,
                    len(lines),
                )
            else:
                diagnostics.empty_token_fragments += 1
        return cached

    lines = load_java_file(resolved, file_cache)
    if lines is None:
        diagnostics.record_missing_file(str(resolved))
        token_cache[cache_key] = ((), ())
        return (), ()

    total_lines = len(lines)
    start_idx = fragment.start_line - 1
    end_idx = start_idx + fragment.line_length

    if (
        fragment.start_line < 1
        or fragment.line_length < 1
        or fragment.start_line > total_lines
        or end_idx > total_lines
    ):
        diagnostics.record_invalid_range(
            str(resolved),
            fragment.start_line,
            fragment.line_length,
            total_lines,
        )
        token_cache[cache_key] = ((), ())
        return (), ()

    snippet = "\n".join(lines[start_idx:end_idx])
    tokens = tokenize_java(snippet, strict_type2=strict_type2)
    token_cache[cache_key] = tokens
    if not tokens[0]:
        diagnostics.empty_token_fragments += 1
    return tokens


# ---------------------------------------------------------------------------
# Clone Classification
# ---------------------------------------------------------------------------


def classify_pair(tokens_a: TokenPair, tokens_b: TokenPair) -> str:
    """Classify a single pair of tokenized fragments into Type-1, Type-2, or Type-3."""
    t1_a, t2_a = tokens_a
    t1_b, t2_b = tokens_b

    if t1_a and t1_a == t1_b:
        return "Type-1"
    if t2_a and t2_a == t2_b:
        return "Type-2"
    return "Type-3"


def classify_group(
    group: CloneGroup,
    repo_root: Path,
    file_cache: FileCache,
    token_cache: TokenCache,
    diagnostics: Diagnostics,
    strict_type2: bool = False,
) -> GroupClassification:
    """Classify all fragment pairs in a clone group and determine the group type.

    Group classification rules:
    - Type-1: all pairs in the group are Type-1.
    - Type-2: all pairs are Type-1 and/or Type-2 (with at least one Type-2).
    - Type-3: at least one pair in the group is Type-3.
    """
    fragment_tokens: list[TokenPair] = [
        extract_fragment_tokens(
            fragment=frag,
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
        group_type = "Type-3"
    elif type2_pairs > 0:
        group_type = "Type-2"
    else:
        group_type = "Type-1"

    line_lengths = [frag.line_length for frag in group.fragments]
    max_dist = max(frag.dist for frag in group.fragments)
    first_frag = group.fragments[0]
    sample_file = format_display_path(
        first_frag.resolved_path, first_frag.raw_file, repo_root
    )

    return GroupClassification(
        group_id=group.group_id,
        clone_type=group_type,
        num_fragments=len(group.fragments),
        num_pairs=num_pairs,
        type1_pairs=type1_pairs,
        type2_pairs=type2_pairs,
        type3_pairs=type3_pairs,
        min_lines=min(line_lengths),
        avg_lines=statistics.fmean(line_lengths),
        max_lines=max(line_lengths),
        max_dist=max_dist,
        sample_file=sample_file,
    )


# ---------------------------------------------------------------------------
# Summary Computation, Printing & Export
# ---------------------------------------------------------------------------


def _pct(part: int, total: int) -> float:
    return round((part / total) * 100.0, 2) if total > 0 else 0.0


def build_summary(
    groups: list[CloneGroup],
    classifications: list[GroupClassification],
    diagnostics: Diagnostics,
    config: dict[str, Any],
) -> dict[str, Any]:
    """Aggregate global statistics across all valid clone groups and fragments."""
    all_fragments = [frag for grp in groups for frag in grp.fragments]
    total_groups = len(classifications)
    total_fragments = len(all_fragments)
    total_pairs = sum(item.num_pairs for item in classifications)

    unique_files: set[str] = {
        str(frag.resolved_path) if frag.resolved_path is not None else frag.raw_file
        for frag in all_fragments
    }

    group_counts: Counter[str] = Counter(item.clone_type for item in classifications)
    pair_counts: dict[str, int] = {
        "Type-1": sum(item.type1_pairs for item in classifications),
        "Type-2": sum(item.type2_pairs for item in classifications),
        "Type-3": sum(item.type3_pairs for item in classifications),
    }

    line_lengths = [frag.line_length for frag in all_fragments]
    if line_lengths:
        line_stats: dict[str, Optional[float]] = {
            "min": min(line_lengths),
            "median": round(float(statistics.median(line_lengths)), 2),
            "mean": round(float(statistics.fmean(line_lengths)), 2),
            "max": max(line_lengths),
        }
    else:
        line_stats = {"min": None, "median": None, "mean": None, "max": None}

    fragments_over_100 = sum(
        1 for length in line_lengths if length > LONG_FRAGMENT_THRESHOLD
    )

    return {
        "config": config,
        "totals": {
            "valid_clone_groups": total_groups,
            "total_clone_fragments": total_fragments,
            "total_clone_pairs": total_pairs,
            "unique_java_files": len(unique_files),
            "fragments_over_100_lines": fragments_over_100,
            "fragments_over_100_lines_pct": _pct(fragments_over_100, total_fragments),
        },
        "group_distribution": {
            ctype: {
                "count": group_counts.get(ctype, 0),
                "percentage": _pct(group_counts.get(ctype, 0), total_groups),
            }
            for ctype in CLONE_TYPES
        },
        "pair_distribution": {
            ctype: {
                "count": pair_counts[ctype],
                "percentage": _pct(pair_counts[ctype], total_pairs),
            }
            for ctype in CLONE_TYPES
        },
        "fragment_line_stats": line_stats,
        "diagnostics": {
            "missing_files": diagnostics.missing_files,
            "unique_missing_files": len(diagnostics.unique_missing_paths),
            "invalid_ranges": diagnostics.invalid_ranges,
            "skipped_empty_groups": diagnostics.skipped_empty_groups,
            "skipped_single_fragment_groups": diagnostics.skipped_single_fragment_groups,
            "unparsed_lines": diagnostics.unparsed_lines,
            "empty_token_fragments": diagnostics.empty_token_fragments,
            "missing_file_samples": diagnostics.missing_file_samples,
            "invalid_range_samples": diagnostics.invalid_range_samples,
            "unparsed_line_samples": diagnostics.unparsed_line_samples,
        },
    }


def export_results(
    classifications: list[GroupClassification],
    summary: dict[str, Any],
    out_dir: Path,
) -> tuple[Path, Path]:
    """Write per-group CSV and aggregate JSON summary into `out_dir`."""
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "ringkasan_deckard_groups.csv"
    json_path = out_dir / "ringkasan_deckard_summary.json"

    fieldnames = [
        "group_id",
        "clone_type",
        "num_fragments",
        "num_pairs",
        "type1_pairs",
        "type2_pairs",
        "type3_pairs",
        "min_lines",
        "avg_lines",
        "max_lines",
        "max_dist",
        "sample_file",
    ]

    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for item in classifications:
            writer.writerow(
                {
                    "group_id": item.group_id,
                    "clone_type": item.clone_type,
                    "num_fragments": item.num_fragments,
                    "num_pairs": item.num_pairs,
                    "type1_pairs": item.type1_pairs,
                    "type2_pairs": item.type2_pairs,
                    "type3_pairs": item.type3_pairs,
                    "min_lines": item.min_lines,
                    "avg_lines": f"{item.avg_lines:.2f}",
                    "max_lines": item.max_lines,
                    "max_dist": item.max_dist,
                    "sample_file": item.sample_file,
                }
            )

    with json_path.open("w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)

    return csv_path, json_path


def print_summary(
    summary: dict[str, Any],
    csv_path: Path,
    json_path: Path,
) -> None:
    """Print a clean, readable terminal report of the analysis results."""
    cfg = summary["config"]
    totals = summary["totals"]
    group_dist = summary["group_distribution"]
    pair_dist = summary["pair_distribution"]
    line_stats = summary["fragment_line_stats"]
    diag = summary["diagnostics"]

    sep = "=" * 68
    sub = "-" * 68

    print(sep)
    print("RINGKASAN ANALISIS DECKARD CODE CLONE")
    print(sep)
    print(f"Input Deckard    : {cfg['input']}")
    print(f"Repo Root        : {cfg['repo_root']}")
    print(f"Mode Type-2      : {cfg['type2_mode']}")
    print(sub)
    print(f"Total Clone Groups (valid) : {totals['valid_clone_groups']:,}")
    print(f"Total Clone Fragments      : {totals['total_clone_fragments']:,}")
    print(f"Total Clone Pairs          : {totals['total_clone_pairs']:,}")
    print(f"File Java Unik Terlibat    : {totals['unique_java_files']:,}")
    print(sub)

    print("Distribusi Level Clone Group:")
    for ctype in CLONE_TYPES:
        entry = group_dist[ctype]
        print(f"  {ctype:<8}: {entry['count']:>10,} ({entry['percentage']:>6.2f}%)")

    print("\nDistribusi Level Clone Pair:")
    for ctype in CLONE_TYPES:
        entry = pair_dist[ctype]
        print(f"  {ctype:<8}: {entry['count']:>10,} ({entry['percentage']:>6.2f}%)")

    print(sub)
    print("Statistik Panjang Baris Fragmen:")
    if line_stats["min"] is not None:
        print(
            f"  min={line_stats['min']:,} | median={line_stats['median']:.2f} "
            f"| mean={line_stats['mean']:.2f} | max={line_stats['max']:,}"
        )
    else:
        print("  Tidak ada fragmen valid.")
    print(
        f"  Fragmen > {LONG_FRAGMENT_THRESHOLD} baris       : "
        f"{totals['fragments_over_100_lines']:,} "
        f"({totals['fragments_over_100_lines_pct']:.2f}%)"
    )

    print(sub)
    print("Diagnostik & Edge-Case:")
    print(
        f"  missing_files                  : {diag['missing_files']:,} "
        f"(unik: {diag['unique_missing_files']:,})"
    )
    print(f"  invalid_ranges                 : {diag['invalid_ranges']:,}")
    print(f"  skipped_single_fragment_groups : {diag['skipped_single_fragment_groups']:,}")
    if diag["skipped_empty_groups"]:
        print(f"  skipped_empty_groups           : {diag['skipped_empty_groups']:,}")
    if diag["unparsed_lines"]:
        print(f"  unparsed_lines                 : {diag['unparsed_lines']:,}")
    if diag["empty_token_fragments"]:
        print(f"  empty_token_fragments          : {diag['empty_token_fragments']:,}")

    if diag["missing_file_samples"]:
        print("\n  Contoh missing_files (maks 10):")
        for sample in diag["missing_file_samples"]:
            print(f"    - {sample}")

    if diag["invalid_range_samples"]:
        print("\n  Contoh invalid_ranges (maks 10):")
        for sample in diag["invalid_range_samples"]:
            print(f"    - {sample}")

    if diag["unparsed_line_samples"]:
        print("\n  Contoh unparsed_lines (maks 10):")
        for sample in diag["unparsed_line_samples"]:
            print(f"    - {sample}")

    print(sub)
    print(f"Output CSV       : {csv_path}")
    print(f"Output JSON      : {json_path}")
    print(sep)


# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------


def resolve_default_input() -> Path:
    """Resolve default Deckard input path with automatic filename fallback."""
    script_project_root = Path(__file__).resolve().parent.parent
    search_roots = (Path.cwd(), script_project_root)

    for rel_candidate in DEFAULT_INPUT_CANDIDATES:
        for base in search_roots:
            candidate = base / rel_candidate
            if candidate.is_file():
                return candidate

    return DEFAULT_INPUT_CANDIDATES[0]


def build_arg_parser() -> argparse.ArgumentParser:
    """Create and configure the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description=(
            "Parse, summarize, and classify Deckard code clone detection results "
            "(Type-1, Type-2, Type-3) for a local Java repository."
        )
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=None,
        help=(
            "Path file output Deckard. Default mencari "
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
        help=f"Folder output hasil analisis (default: {DEFAULT_OUT_DIR}).",
    )
    parser.add_argument(
        "--strict-type2",
        action="store_true",
        help=(
            "Aktifkan consistent identifier renaming (ID_0, ID_1, ...) "
            "sebagai alternatif dari blind renaming (ID) pada klasifikasi Type-2."
        ),
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """CLI entry point for analyzing Deckard output."""
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    input_path: Path = args.input if args.input is not None else resolve_default_input()
    repo_root: Path = args.repo_root
    out_dir: Path = args.out_dir
    strict_type2: bool = args.strict_type2

    if not input_path.is_file():
        print(
            f"[ERROR] File output Deckard tidak ditemukan: {input_path}",
            file=sys.stderr,
        )
        return 1

    if not repo_root.is_dir():
        print(
            f"[WARNING] Direktori --repo-root tidak ditemukan: {repo_root}. "
            "Skrip tetap lanjut namun file Java mungkin tercatat sebagai missing_files.",
            file=sys.stderr,
        )

    diagnostics = Diagnostics()
    file_cache: FileCache = {}
    token_cache: TokenCache = {}

    groups = parse_deckard_file(input_path, repo_root, diagnostics)
    classifications = [
        classify_group(
            group=group,
            repo_root=repo_root,
            file_cache=file_cache,
            token_cache=token_cache,
            diagnostics=diagnostics,
            strict_type2=strict_type2,
        )
        for group in groups
    ]

    config: dict[str, Any] = {
        "input": str(input_path.resolve()),
        "repo_root": str(repo_root.resolve()),
        "out_dir": str(out_dir.resolve()),
        "strict_type2": strict_type2,
        "type2_mode": (
            "consistent_renaming (ID_0, ID_1, ...)"
            if strict_type2
            else "blind_renaming (ID)"
        ),
    }

    summary = build_summary(groups, classifications, diagnostics, config)
    csv_path, json_path = export_results(classifications, summary, out_dir)
    print_summary(summary, csv_path, json_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
