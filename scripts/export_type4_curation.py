#!/usr/bin/env python3
"""Export manual curation templates (CSV, Markdown, and interactive Excel) for Stage-2 Type-4 clones.

Reads fine-tuned GraphCodeBERT reranking pairs (`type4_finetuned_pairs.csv`),
filters candidates by `--min-prob` sorted by `rank` ascending, joins source code
from `type4_stage1_pool.jsonl`, and produces:
  1. `type4_manual_curation_top{N}.csv`   (UTF-8 with BOM for Excel/Sheets)
  2. `type4_curation_code_top{N}.md`      (full Java source code per pair for inspection)
  3. `type4_manual_curation_top{N}.xlsx`  (optional 3-tab workbook with dropdowns & live formulas)
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

# ---------------------------------------------------------------------------
# Constants & Rubric Definitions
# ---------------------------------------------------------------------------

DEFAULT_PAIRS_CSV = Path("hasil_deteksi") / "type4_finetuned_pairs.csv"
DEFAULT_POOL_JSONL = Path("hasil_deteksi") / "type4_stage1_pool.jsonl"
DEFAULT_OUT_DIR = Path("hasil_deteksi")
DEFAULT_MIN_PROB = 0.95

SCOPES: tuple[str, str, str] = ("same_class", "same_package", "cross_package")

LABEL_VALIDASI_RUBRIC: tuple[tuple[str, str, str], ...] = (
    (
        "TP_Strict_Type4",
        "True Positive (Strict)",
        "Kedua metode menjalankan fungsi/perilaku semantik yang sama secara utuh dengan implementasi sintaksis berbeda.",
    ),
    (
        "TP_Partial_Semantic",
        "True Positive (Relaxed)",
        "Sebagian besar logika/tujuan semantik ekuivalen, namun terdapat perbedaan detail minor atau variasi konteks.",
    ),
    (
        "FP_Different_Function",
        "False Positive",
        "Kedua metode memiliki tujuan/fungsi berbeda meski memakai API, struktur kontrol, atau domain objek yang mirip.",
    ),
    (
        "FP_Opposite_Operation",
        "False Positive",
        "Kedua metode melakukan operasi komplementer/berlawanan (misal add vs remove, atas vs bawah, serialize vs deserialize).",
    ),
    (
        "FP_Wrapper_or_Helper",
        "False Positive",
        "Salah satu/kedua metode hanya delegator tipis, adapter, atau utilitas umum tanpa duplikasi logika semantik sejati.",
    ),
    (
        "FP_Intentional_Polymorphism",
        "False Positive",
        "Kesamaan perilaku merupakan bagian desain polimorfisme/hierarki kelas yang disengaja dan tidak seharusnya digabung.",
    ),
)

KELAYAKAN_REFACTORING_RUBRIC: tuple[tuple[str, str, str], ...] = (
    (
        "Refactorable",
        "Layak Penuh",
        "Dapat direfaktor langsung menjadi abstraksi/metode bersama tanpa merusak desain atau API publik.",
    ),
    (
        "Partial_Extract_Helper",
        "Layak Parsial",
        "Tidak ideal disatukan penuh, tetapi sub-logika intinya layak diekstrak ke metode helper bersama.",
    ),
    (
        "Not_Refactorable",
        "Tidak Layak",
        "False positive, atau risiko/biaya refactoring lebih tinggi dibanding manfaatnya (coupling, breaking API, readability).",
    ),
)

STRATEGI_REFACTORING_RUBRIC: tuple[tuple[str, str, str], ...] = (
    (
        "Extract_Method",
        "same_class",
        "Ekstrak blok logika bersama ke metode privat/protected di dalam kelas yang sama.",
    ),
    (
        "Pull_Up_Method",
        "same_package / hierarki",
        "Naikkan logika bersama ke superclass atau abstract class yang sama.",
    ),
    (
        "Extract_Utility_Helper",
        "same_package / cross_package",
        "Pindahkan logika bersama ke kelas helper/utilitas statis atau komponen kolaborator.",
    ),
    (
        "Template_or_Strategy",
        "hierarki / cross_package",
        "Pisahkan kerangka algoritma umum dan bagian yang bervariasi dengan Template Method atau Strategy Pattern.",
    ),
    (
        "None",
        "Tidak Ada",
        "Tidak dilakukan refactoring (untuk kasus Not_Refactorable atau False Positive).",
    ),
)

CSV_FIELDNAMES: list[str] = [
    "rank",
    "stage1_pair_id",
    "clone_prob",
    "prob_ab",
    "prob_ba",
    "prob_diff",
    "semantic_sim",
    "token_jaccard",
    "token_seq_ratio",
    "scope",
    "return_type",
    "metode_a",
    "lokasi_a",
    "eff_lines_a",
    "metode_b",
    "lokasi_b",
    "eff_lines_b",
    "label_validasi",
    "kelayakan_refactoring",
    "strategi_refactoring",
    "alasan_catatan",
]


# ---------------------------------------------------------------------------
# Data Models
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class CurationPair:
    """Normalized Stage-2 candidate pair ready for manual curation export."""

    rank: int
    stage1_pair_id: int
    clone_prob: float
    prob_ab: float
    prob_ba: float
    prob_diff: float
    semantic_sim: float
    token_jaccard: float
    token_seq_ratio: float
    scope: str
    return_type: str
    file_a: str
    class_a: str
    method_a: str
    start_a: int
    end_a: int
    eff_lines_a: int
    file_b: str
    class_b: str
    method_b: str
    start_b: int
    end_b: int
    eff_lines_b: int

    @property
    def metode_a(self) -> str:
        return f"{self.class_a}.{self.method_a}" if self.class_a else self.method_a

    @property
    def lokasi_a(self) -> str:
        return f"{self.file_a}:{self.start_a}-{self.end_a}"

    @property
    def metode_b(self) -> str:
        return f"{self.class_b}.{self.method_b}" if self.class_b else self.method_b

    @property
    def lokasi_b(self) -> str:
        return f"{self.file_b}:{self.start_b}-{self.end_b}"


# ---------------------------------------------------------------------------
# Loading & Filtering Helpers
# ---------------------------------------------------------------------------


def _parse_int(value: Any, default: int = 0) -> int:
    try:
        return int(float(str(value).strip()))
    except (TypeError, ValueError):
        return default


def _parse_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        return default


def _format_return_type(row: dict[str, str]) -> str:
    direct = (row.get("return_type") or "").strip()
    if direct:
        return direct
    ret_a = (row.get("return_type_a") or "").strip()
    ret_b = (row.get("return_type_b") or "").strip()
    if ret_a and ret_b:
        return ret_a if ret_a == ret_b else f"{ret_a} / {ret_b}"
    return ret_a or ret_b or "<unknown>"


def load_and_filter_pairs(
    pairs_csv: Path,
    min_prob: float,
) -> tuple[list[CurationPair], int]:
    """Load `type4_finetuned_pairs.csv`, filter by `clone_prob >= min_prob`, sort by `rank`."""
    total_rows = 0
    selected: list[CurationPair] = []

    with pairs_csv.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for row_idx, row in enumerate(reader, start=1):
            total_rows += 1
            clone_prob = _parse_float(row.get("clone_prob"), -1.0)
            if clone_prob < min_prob:
                continue

            rank = _parse_int(row.get("rank"), row_idx)
            stage1_id = _parse_int(row.get("stage1_pair_id"), _parse_int(row.get("pair_id"), 0))

            selected.append(
                CurationPair(
                    rank=rank,
                    stage1_pair_id=stage1_id,
                    clone_prob=clone_prob,
                    prob_ab=_parse_float(row.get("prob_ab")),
                    prob_ba=_parse_float(row.get("prob_ba")),
                    prob_diff=_parse_float(row.get("prob_diff")),
                    semantic_sim=_parse_float(row.get("semantic_sim")),
                    token_jaccard=_parse_float(row.get("token_jaccard")),
                    token_seq_ratio=_parse_float(row.get("token_seq_ratio")),
                    scope=(row.get("scope") or "").strip(),
                    return_type=_format_return_type(row),
                    file_a=(row.get("file_a") or "").strip(),
                    class_a=(row.get("class_a") or "").strip(),
                    method_a=(row.get("method_a") or "").strip(),
                    start_a=_parse_int(row.get("start_a")),
                    end_a=_parse_int(row.get("end_a")),
                    eff_lines_a=_parse_int(row.get("eff_lines_a")),
                    file_b=(row.get("file_b") or "").strip(),
                    class_b=(row.get("class_b") or "").strip(),
                    method_b=(row.get("method_b") or "").strip(),
                    start_b=_parse_int(row.get("start_b")),
                    end_b=_parse_int(row.get("end_b")),
                    eff_lines_b=_parse_int(row.get("eff_lines_b")),
                )
            )

    selected.sort(key=lambda item: (item.rank, -item.clone_prob, item.stage1_pair_id))
    return selected, total_rows


def load_pool_records_by_ids(
    pool_jsonl: Path,
    needed_ids: set[int],
) -> tuple[dict[int, dict[str, Any]], bool]:
    """Stream `type4_stage1_pool.jsonl` and retain only entries matching `needed_ids`."""
    if not pool_jsonl.is_file():
        return {}, False

    records: dict[int, dict[str, Any]] = {}
    if not needed_ids:
        return records, True

    with pool_jsonl.open("r", encoding="utf-8") as fh:
        for raw_line in fh:
            line = raw_line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            pid = _parse_int(obj.get("pair_id"), -1)
            if pid in needed_ids:
                records[pid] = obj
                if len(records) == len(needed_ids):
                    break

    return records, True


# ---------------------------------------------------------------------------
# Output 1: CSV Template (UTF-8-SIG)
# ---------------------------------------------------------------------------


def export_curation_csv(pairs: list[CurationPair], out_path: Path) -> Path:
    """Write manual curation CSV template with `utf-8-sig` encoding."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_FIELDNAMES)
        writer.writeheader()
        for p in pairs:
            writer.writerow(
                {
                    "rank": p.rank,
                    "stage1_pair_id": p.stage1_pair_id,
                    "clone_prob": f"{p.clone_prob:.6f}",
                    "prob_ab": f"{p.prob_ab:.6f}",
                    "prob_ba": f"{p.prob_ba:.6f}",
                    "prob_diff": f"{p.prob_diff:.6f}",
                    "semantic_sim": f"{p.semantic_sim:.4f}",
                    "token_jaccard": f"{p.token_jaccard:.4f}",
                    "token_seq_ratio": f"{p.token_seq_ratio:.4f}",
                    "scope": p.scope,
                    "return_type": p.return_type,
                    "metode_a": p.metode_a,
                    "lokasi_a": p.lokasi_a,
                    "eff_lines_a": p.eff_lines_a,
                    "metode_b": p.metode_b,
                    "lokasi_b": p.lokasi_b,
                    "eff_lines_b": p.eff_lines_b,
                    "label_validasi": "",
                    "kelayakan_refactoring": "",
                    "strategi_refactoring": "",
                    "alasan_catatan": "",
                }
            )
    return out_path


# ---------------------------------------------------------------------------
# Output 2: Markdown Source Code Inspection File
# ---------------------------------------------------------------------------


def export_curation_markdown(
    pairs: list[CurationPair],
    pool_records: dict[int, dict[str, Any]],
    min_prob: float,
    out_path: Path,
) -> tuple[Path, int]:
    """Write full Java source code blocks for each curated pair to Markdown."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    missing_code_count = 0

    md_lines: list[str] = [
        f"# Inspeksi Kode Kurasi Manual Type-4 (Top {len(pairs)}, `clone_prob >= {min_prob}`)",
        "",
        f"- **Total Pasangan**: `{len(pairs):,}`",
        f"- **Ambang `clone_prob`**: `>= {min_prob}`",
        "",
    ]

    if not pairs:
        md_lines.append("_Tidak ada pasangan yang memenuhi ambang `--min-prob`._")
    else:
        for p in pairs:
            pool_item = pool_records.get(p.stage1_pair_id)
            if pool_item is None:
                missing_code_count += 1
                code_a = "// [Kode sumber tidak ditemukan di type4_stage1_pool.jsonl]"
                code_b = "// [Kode sumber tidak ditemukan di type4_stage1_pool.jsonl]"
                sig_a = ""
                sig_b = ""
            else:
                code_a = (
                    pool_item.get("code_a")
                    or pool_item.get("body_a")
                    or "// [code_a kosong]"
                )
                code_b = (
                    pool_item.get("code_b")
                    or pool_item.get("body_b")
                    or "// [code_b kosong]"
                )
                sig_a = str(pool_item.get("signature_a") or "").strip()
                sig_b = str(pool_item.get("signature_b") or "").strip()

            md_lines.extend(
                [
                    "---",
                    "",
                    f"## Rank #{p.rank} — Stage-1 Pair #{p.stage1_pair_id} (`{p.scope}`)",
                    "",
                    "| Metrik | Nilai |",
                    "| :--- | :--- |",
                    f"| `clone_prob` | **{p.clone_prob:.6f}** (`prob_ab={p.prob_ab:.6f}`, `prob_ba={p.prob_ba:.6f}`) |",
                    f"| `prob_diff` | `{p.prob_diff:.6f}` |",
                    f"| `semantic_sim` (Stage-1) | `{p.semantic_sim:.4f}` |",
                    f"| `token_jaccard` (Type-2) | `{p.token_jaccard:.4f}` |",
                    f"| `token_seq_ratio` (Type-2) | `{p.token_seq_ratio:.4f}` |",
                    f"| `scope` | `{p.scope}` |",
                    f"| `return_type` | `{p.return_type}` |",
                    "",
                    f"### Metode A — `{p.metode_a}`",
                    f"- **Lokasi**: `{p.lokasi_a}` (`{p.eff_lines_a}` baris efektif)",
                ]
            )
            if sig_a:
                md_lines.append(f"- **Signature**: `{sig_a}`")
            md_lines.extend(
                [
                    "",
                    "```java",
                    code_a,
                    "```",
                    "",
                    f"### Metode B — `{p.metode_b}`",
                    f"- **Lokasi**: `{p.lokasi_b}` (`{p.eff_lines_b}` baris efektif)",
                ]
            )
            if sig_b:
                md_lines.append(f"- **Signature**: `{sig_b}`")
            md_lines.extend(
                [
                    "",
                    "```java",
                    code_b,
                    "```",
                    "",
                ]
            )

    out_path.write_text("\n".join(md_lines), encoding="utf-8")
    return out_path, missing_code_count


# ---------------------------------------------------------------------------
# Output 3: Interactive Excel Workbook (Optional via openpyxl)
# ---------------------------------------------------------------------------


def export_curation_xlsx(
    pairs: list[CurationPair],
    min_prob: float,
    out_path: Path,
) -> Optional[Path]:
    """Create a 3-tab Excel workbook with live evaluation formulas and dropdown validation.

    Returns `None` (without raising) if `openpyxl` is not installed.
    """
    try:
        from openpyxl import Workbook  # type: ignore[import-not-found]
        from openpyxl.styles import Alignment, Border, Font, PatternFill, Side  # type: ignore[import-not-found]
        from openpyxl.utils import get_column_letter  # type: ignore[import-not-found]
        from openpyxl.worksheet.datavalidation import DataValidation  # type: ignore[import-not-found]
    except ImportError:
        print(
            "[INFO] Paket 'openpyxl' tidak terpasang; ekspor Excel (.xlsx) dilewati. "
            "Instal dengan 'pip install openpyxl' jika membutuhkan workbook interaktif."
        )
        return None

    out_path.parent.mkdir(parents=True, exist_ok=True)
    n_pairs = len(pairs)
    data_sheet_name = f"Kurasi_Top{n_pairs}"
    if len(data_sheet_name) > 31:
        data_sheet_name = data_sheet_name[:31]
    rubric_sheet_name = "Panduan_Rubrik"

    wb = Workbook()
    ws_summary = wb.active
    ws_summary.title = "Ringkasan_Kurasi"
    ws_data = wb.create_sheet(title=data_sheet_name)
    ws_rubric = wb.create_sheet(title=rubric_sheet_name)

    # Shared styles
    thin_side = Side(style="thin", color="D0D7DE")
    cell_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    title_font = Font(name="Calibri", size=14, bold=True, color="1F3864")
    section_font = Font(name="Calibri", size=11, bold=True, color="1F3864")
    header_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    bold_font = Font(name="Calibri", size=10, bold=True)
    regular_font = Font(name="Calibri", size=10)

    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    manual_header_fill = PatternFill(start_color="2E75B6", end_color="2E75B6", fill_type="solid")
    section_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
    highlight_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
    zebra_fill = PatternFill(start_color="F7F9FC", end_color="F7F9FC", fill_type="solid")

    # -----------------------------------------------------------------------
    # Tab 3: Panduan_Rubrik (populated first so dropdown row ranges are exact)
    # -----------------------------------------------------------------------
    ws_rubric["A1"] = "Panduan Rubrik & Nilai Dropdown Kurasi Manual Type-4"
    ws_rubric["A1"].font = title_font

    def write_rubric_table(
        start_row: int,
        section_title: str,
        col2_header: str,
        rows_data: tuple[tuple[str, str, str], ...],
    ) -> tuple[int, int, int]:
        ws_rubric.cell(row=start_row, column=1, value=section_title).font = section_font
        hdr_row = start_row + 1
        for col_idx, text in enumerate(("Nilai Dropdown", col2_header, "Definisi Singkat"), start=1):
            c = ws_rubric.cell(row=hdr_row, column=col_idx, value=text)
            c.font = header_font
            c.fill = header_fill
            c.border = cell_border
            c.alignment = Alignment(horizontal="left", vertical="center")

        first_val_row = hdr_row + 1
        for offset, (val, cat, desc) in enumerate(rows_data):
            r = first_val_row + offset
            c1 = ws_rubric.cell(row=r, column=1, value=val)
            c2 = ws_rubric.cell(row=r, column=2, value=cat)
            c3 = ws_rubric.cell(row=r, column=3, value=desc)
            c1.font = bold_font
            c2.font = regular_font
            c3.font = regular_font
            for c in (c1, c2, c3):
                c.border = cell_border
                c.alignment = Alignment(vertical="top", wrap_text=True)
        last_val_row = first_val_row + len(rows_data) - 1
        return first_val_row, last_val_row, last_val_row + 2

    lbl_r1, lbl_r2, next_r = write_rubric_table(
        3, "1. Kolom label_validasi", "Kategori", LABEL_VALIDASI_RUBRIC
    )
    ref_r1, ref_r2, next_r = write_rubric_table(
        next_r, "2. Kolom kelayakan_refactoring", "Status", KELAYAKAN_REFACTORING_RUBRIC
    )
    str_r1, str_r2, _ = write_rubric_table(
        next_r, "3. Kolom strategi_refactoring", "Cakupan Umum", STRATEGI_REFACTORING_RUBRIC
    )

    ws_rubric.column_dimensions["A"].width = 30
    ws_rubric.column_dimensions["B"].width = 26
    ws_rubric.column_dimensions["C"].width = 82
    ws_rubric.freeze_panes = "A3"

    # -----------------------------------------------------------------------
    # Tab 2: Kurasi_Top{N}
    # -----------------------------------------------------------------------
    manual_columns = {
        "label_validasi",
        "kelayakan_refactoring",
        "strategi_refactoring",
        "alasan_catatan",
    }

    for col_idx, field_name in enumerate(CSV_FIELDNAMES, start=1):
        cell = ws_data.cell(row=1, column=col_idx, value=field_name)
        cell.font = header_font
        cell.fill = manual_header_fill if field_name in manual_columns else header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = cell_border
    ws_data.row_dimensions[1].height = 24

    for row_idx, p in enumerate(pairs, start=2):
        row_values: list[Any] = [
            p.rank,
            p.stage1_pair_id,
            round(p.clone_prob, 6),
            round(p.prob_ab, 6),
            round(p.prob_ba, 6),
            round(p.prob_diff, 6),
            round(p.semantic_sim, 4),
            round(p.token_jaccard, 4),
            round(p.token_seq_ratio, 4),
            p.scope,
            p.return_type,
            p.metode_a,
            p.lokasi_a,
            p.eff_lines_a,
            p.metode_b,
            p.lokasi_b,
            p.eff_lines_b,
            None,
            None,
            None,
            None,
        ]
        use_zebra = (row_idx % 2 == 1)
        for col_idx, val in enumerate(row_values, start=1):
            cell = ws_data.cell(row=row_idx, column=col_idx, value=val)
            cell.font = regular_font
            cell.border = cell_border
            if use_zebra and col_idx <= 17:
                cell.fill = zebra_fill

            if col_idx in (1, 2, 14, 17):
                cell.number_format = "0"
                cell.alignment = Alignment(horizontal="right", vertical="top")
            elif col_idx in (3, 4, 5, 6):
                cell.number_format = "0.000000"
                cell.alignment = Alignment(horizontal="right", vertical="top")
            elif col_idx in (7, 8, 9):
                cell.number_format = "0.0000"
                cell.alignment = Alignment(horizontal="right", vertical="top")
            elif col_idx == 21:
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
            else:
                cell.alignment = Alignment(horizontal="left", vertical="top")

    last_data_row = max(2, n_pairs + 1)
    ws_data.freeze_panes = "B2"
    ws_data.auto_filter.ref = f"A1:{get_column_letter(len(CSV_FIELDNAMES))}{last_data_row}"

    # Attach dropdown validations referencing Panduan_Rubrik ranges
    dv_label = DataValidation(
        type="list",
        formula1=f"={rubric_sheet_name}!$A${lbl_r1}:$A${lbl_r2}",
        allow_blank=True,
    )
    dv_label.errorTitle = "Nilai tidak valid"
    dv_label.error = "Pilih nilai label_validasi dari daftar dropdown Panduan_Rubrik."

    dv_refactor = DataValidation(
        type="list",
        formula1=f"={rubric_sheet_name}!$A${ref_r1}:$A${ref_r2}",
        allow_blank=True,
    )
    dv_refactor.errorTitle = "Nilai tidak valid"
    dv_refactor.error = "Pilih nilai kelayakan_refactoring dari daftar dropdown Panduan_Rubrik."

    dv_strategy = DataValidation(
        type="list",
        formula1=f"={rubric_sheet_name}!$A${str_r1}:$A${str_r2}",
        allow_blank=True,
    )
    dv_strategy.errorTitle = "Nilai tidak valid"
    dv_strategy.error = "Pilih nilai strategi_refactoring dari daftar dropdown Panduan_Rubrik."

    ws_data.add_data_validation(dv_label)
    ws_data.add_data_validation(dv_refactor)
    ws_data.add_data_validation(dv_strategy)

    dv_label.add(f"R2:R{last_data_row}")
    dv_refactor.add(f"S2:S{last_data_row}")
    dv_strategy.add(f"T2:T{last_data_row}")

    col_widths = {
        1: 8,
        2: 14,
        3: 12,
        4: 12,
        5: 12,
        6: 12,
        7: 13,
        8: 14,
        9: 15,
        10: 16,
        11: 16,
        12: 34,
        13: 48,
        14: 11,
        15: 34,
        16: 48,
        17: 11,
        18: 28,
        19: 24,
        20: 25,
        21: 42,
    }
    for col_idx, width in col_widths.items():
        ws_data.column_dimensions[get_column_letter(col_idx)].width = width

    # -----------------------------------------------------------------------
    # Tab 1: Ringkasan_Kurasi (dynamic Excel formulas)
    # -----------------------------------------------------------------------
    ds = f"'{data_sheet_name}'"
    rng_rank = f"{ds}!$A$2:$A${last_data_row}"
    rng_scope = f"{ds}!$J$2:$J${last_data_row}"
    rng_label = f"{ds}!$R$2:$R${last_data_row}"
    rng_ref = f"{ds}!$S$2:$S${last_data_row}"
    rng_strat = f"{ds}!$T$2:$T${last_data_row}"

    ws_summary["A1"] = f"Ringkasan Kurasi Manual Semantic Clone Type-4 (Top {n_pairs})"
    ws_summary["A1"].font = title_font
    ws_summary["A2"] = f"Filter otomatis: clone_prob >= {min_prob} | Sheet data: {data_sheet_name}"
    ws_summary["A2"].font = regular_font

    # Section 1: Progress & Precision Metrics
    ws_summary["A4"] = "1. Progres Kurasi & Metrik Presisi"
    ws_summary["A4"].font = section_font
    for col_idx, text in enumerate(("Metrik", "Nilai", "Keterangan"), start=1):
        c = ws_summary.cell(row=5, column=col_idx, value=text)
        c.font = header_font
        c.fill = header_fill
        c.border = cell_border

    r_total = 6
    r_dinilai = 7
    r_belum = 8
    r_progres = 9
    r_tp_strict = 10
    r_tp_partial = 11
    r_tp_relaxed = 12
    r_fp_total = 13
    r_prec_strict = 14
    r_prec_relaxed = 15
    r_layak_ref = 16

    summary_rows: list[tuple[int, str, str, str, str, bool]] = [
        (r_total, "Total Kandidat", f"=COUNTA({rng_rank})", "0", "Jumlah seluruh pasangan pada tab kurasi", False),
        (r_dinilai, "Sudah Dinilai", f"=COUNTA({rng_label})", "0", "Jumlah baris dengan kolom label_validasi terisi", False),
        (r_belum, "Belum Dinilai", f"=B{r_total}-B{r_dinilai}", "0", "Sisa pasangan yang belum dilabeli", False),
        (r_progres, "Progres Kurasi", f"=IFERROR(B{r_dinilai}/B{r_total}, 0)", "0.00%", "Persentase kandidat yang telah dinilai", False),
        (r_tp_strict, "TP_Strict_Type4", f'=COUNTIF({rng_label}, "TP_Strict_Type4")', "0", "Jumlah True Positive strict Type-4", False),
        (r_tp_partial, "TP_Partial_Semantic", f'=COUNTIF({rng_label}, "TP_Partial_Semantic")', "0", "Jumlah True Positive parsial semantik", False),
        (r_tp_relaxed, "Total TP (Strict + Partial)", f"=B{r_tp_strict}+B{r_tp_partial}", "0", "Gabungan TP_Strict_Type4 dan TP_Partial_Semantic", False),
        (r_fp_total, "Total False Positive (FP_*)", f'=COUNTIF({rng_label}, "FP_*")', "0", "Seluruh pasangan berlabel FP_*", False),
        (r_prec_strict, "Strict Precision", f"=IFERROR(B{r_tp_strict}/B{r_dinilai}, 0)", "0.00%", "TP_Strict_Type4 / Sudah Dinilai", True),
        (r_prec_relaxed, "Relaxed Precision", f"=IFERROR((B{r_tp_strict}+B{r_tp_partial})/B{r_dinilai}, 0)", "0.00%", "(TP_Strict_Type4 + TP_Partial_Semantic) / Sudah Dinilai", True),
        (
            r_layak_ref,
            "Total Layak Refactoring",
            f'=COUNTIF({rng_ref}, "Refactorable")+COUNTIF({rng_ref}, "Partial_Extract_Helper")',
            "0",
            "Refactorable + Partial_Extract_Helper",
            True,
        ),
    ]

    for r_idx, label, formula, num_fmt, note, highlight in summary_rows:
        c1 = ws_summary.cell(row=r_idx, column=1, value=label)
        c2 = ws_summary.cell(row=r_idx, column=2, value=formula)
        c3 = ws_summary.cell(row=r_idx, column=3, value=note)
        c1.font = bold_font if highlight else regular_font
        c2.font = bold_font if highlight else regular_font
        c3.font = regular_font
        c2.number_format = num_fmt
        c2.alignment = Alignment(horizontal="right")
        for c in (c1, c2, c3):
            c.border = cell_border
            if highlight:
                c.fill = highlight_fill

    # Section 2: Breakdown per Scope
    sec2_title_row = r_layak_ref + 2
    ws_summary.cell(row=sec2_title_row, column=1, value="2. Breakdown Evaluasi per Scope Lokasi").font = section_font
    sec2_hdr_row = sec2_title_row + 1
    scope_headers = (
        "Scope",
        "Total Kandidat",
        "Dinilai",
        "TP_Strict",
        "TP_Partial",
        "Total FP",
        "Strict Precision",
        "Relaxed Precision",
        "Layak Refactoring",
    )
    for col_idx, text in enumerate(scope_headers, start=1):
        c = ws_summary.cell(row=sec2_hdr_row, column=col_idx, value=text)
        c.font = header_font
        c.fill = header_fill
        c.border = cell_border
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    scope_first_row = sec2_hdr_row + 1
    for offset, scope_name in enumerate(SCOPES):
        r = scope_first_row + offset
        row_formulas = [
            scope_name,
            f"=COUNTIF({rng_scope}, A{r})",
            f'=COUNTIFS({rng_scope}, A{r}, {rng_label}, "<>")',
            f'=COUNTIFS({rng_scope}, A{r}, {rng_label}, "TP_Strict_Type4")',
            f'=COUNTIFS({rng_scope}, A{r}, {rng_label}, "TP_Partial_Semantic")',
            f'=COUNTIFS({rng_scope}, A{r}, {rng_label}, "FP_*")',
            f"=IFERROR(D{r}/C{r}, 0)",
            f"=IFERROR((D{r}+E{r})/C{r}, 0)",
            f'=COUNTIFS({rng_scope}, A{r}, {rng_ref}, "Refactorable")+COUNTIFS({rng_scope}, A{r}, {rng_ref}, "Partial_Extract_Helper")',
        ]
        for col_idx, val in enumerate(row_formulas, start=1):
            c = ws_summary.cell(row=r, column=col_idx, value=val)
            c.font = bold_font if col_idx == 1 else regular_font
            c.border = cell_border
            if col_idx in (2, 3, 4, 5, 6, 9):
                c.number_format = "0"
                c.alignment = Alignment(horizontal="right")
            elif col_idx in (7, 8):
                c.number_format = "0.00%"
                c.alignment = Alignment(horizontal="right")

    scope_last_row = scope_first_row + len(SCOPES) - 1
    scope_total_row = scope_last_row + 1
    total_formulas = [
        "Total",
        f"=SUM(B{scope_first_row}:B{scope_last_row})",
        f"=SUM(C{scope_first_row}:C{scope_last_row})",
        f"=SUM(D{scope_first_row}:D{scope_last_row})",
        f"=SUM(E{scope_first_row}:E{scope_last_row})",
        f"=SUM(F{scope_first_row}:F{scope_last_row})",
        f"=IFERROR(D{scope_total_row}/C{scope_total_row}, 0)",
        f"=IFERROR((D{scope_total_row}+E{scope_total_row})/C{scope_total_row}, 0)",
        f"=SUM(I{scope_first_row}:I{scope_last_row})",
    ]
    for col_idx, val in enumerate(total_formulas, start=1):
        c = ws_summary.cell(row=scope_total_row, column=col_idx, value=val)
        c.font = bold_font
        c.fill = section_fill
        c.border = cell_border
        if col_idx in (2, 3, 4, 5, 6, 9):
            c.number_format = "0"
            c.alignment = Alignment(horizontal="right")
        elif col_idx in (7, 8):
            c.number_format = "0.00%"
            c.alignment = Alignment(horizontal="right")

    # Section 3: Detailed Distribution by Label, Refactorability, and Strategy
    def write_dist_table(
        start_row: int,
        title: str,
        items: tuple[tuple[str, str, str], ...],
        target_range: str,
        denom_cell: str,
    ) -> int:
        ws_summary.cell(row=start_row, column=1, value=title).font = section_font
        hdr_row = start_row + 1
        for col_idx, text in enumerate(("Kategori", "Jumlah", "Persentase"), start=1):
            c = ws_summary.cell(row=hdr_row, column=col_idx, value=text)
            c.font = header_font
            c.fill = header_fill
            c.border = cell_border
        first_r = hdr_row + 1
        for offset, (key, _, _) in enumerate(items):
            r = first_r + offset
            c1 = ws_summary.cell(row=r, column=1, value=key)
            c2 = ws_summary.cell(row=r, column=2, value=f"=COUNTIF({target_range}, A{r})")
            c3 = ws_summary.cell(row=r, column=3, value=f"=IFERROR(B{r}/{denom_cell}, 0)")
            c1.font = regular_font
            c2.font = regular_font
            c3.font = regular_font
            c2.number_format = "0"
            c3.number_format = "0.00%"
            c2.alignment = Alignment(horizontal="right")
            c3.alignment = Alignment(horizontal="right")
            for c in (c1, c2, c3):
                c.border = cell_border
        return first_r + len(items) + 1

    next_sec = write_dist_table(
        scope_total_row + 2,
        "3. Distribusi Label Validasi (terhadap Sudah Dinilai)",
        LABEL_VALIDASI_RUBRIC,
        rng_label,
        f"$B${r_dinilai}",
    )
    next_sec = write_dist_table(
        next_sec,
        "4. Distribusi Kelayakan Refactoring (terhadap Sudah Dinilai)",
        KELAYAKAN_REFACTORING_RUBRIC,
        rng_ref,
        f"$B${r_dinilai}",
    )
    write_dist_table(
        next_sec,
        "5. Distribusi Strategi Refactoring (terhadap Sudah Dinilai)",
        STRATEGI_REFACTORING_RUBRIC,
        rng_strat,
        f"$B${r_dinilai}",
    )

    summary_widths = {
        1: 32,
        2: 16,
        3: 48,
        4: 13,
        5: 13,
        6: 13,
        7: 16,
        8: 17,
        9: 18,
    }
    for col_idx, width in summary_widths.items():
        ws_summary.column_dimensions[get_column_letter(col_idx)].width = width
    ws_summary.freeze_panes = "A4"

    wb.save(out_path)
    return out_path


# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------


def build_arg_parser() -> argparse.ArgumentParser:
    """Create and configure the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description=(
            "Export manual curation templates (CSV, Markdown source inspection, "
            "and optional interactive Excel workbook) from Stage-2 fine-tuned "
            "GraphCodeBERT Type-4 clone detection results."
        )
    )
    parser.add_argument(
        "--pairs-csv",
        type=Path,
        default=DEFAULT_PAIRS_CSV,
        help=f"Path CSV hasil reranking Stage-2 (default: {DEFAULT_PAIRS_CSV}).",
    )
    parser.add_argument(
        "--pool-jsonl",
        type=Path,
        default=DEFAULT_POOL_JSONL,
        help=(
            "Path JSONL pool kandidat Stage-1 berisi kode sumber metode "
            f"(default: {DEFAULT_POOL_JSONL})."
        ),
    )
    parser.add_argument(
        "--min-prob",
        type=float,
        default=DEFAULT_MIN_PROB,
        help=(
            "Ambang minimum clone_prob untuk masuk daftar kurasi manual "
            f"(default: {DEFAULT_MIN_PROB})."
        ),
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help=f"Folder output file template kurasi (default: {DEFAULT_OUT_DIR}).",
    )
    parser.add_argument(
        "--no-md",
        action="store_true",
        help="Lewati ekspor file Markdown kode sumber.",
    )
    parser.add_argument(
        "--no-xlsx",
        action="store_true",
        help="Lewati ekspor file Excel (.xlsx) interaktif.",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """CLI entry point for exporting Stage-2 Type-4 manual curation assets."""
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if not (0.0 <= args.min_prob <= 1.0):
        print("[ERROR] --min-prob harus berada di rentang [0.0, 1.0].", file=sys.stderr)
        return 1

    pairs_csv: Path = args.pairs_csv
    pool_jsonl: Path = args.pool_jsonl
    out_dir: Path = args.out_dir

    if not pairs_csv.is_file():
        print(f"[ERROR] File --pairs-csv tidak ditemukan: {pairs_csv}", file=sys.stderr)
        return 1

    pairs, total_input_rows = load_and_filter_pairs(pairs_csv, args.min_prob)
    n_pairs = len(pairs)

    csv_path = out_dir / f"type4_manual_curation_top{n_pairs}.csv"
    md_path = out_dir / f"type4_curation_code_top{n_pairs}.md"
    xlsx_path = out_dir / f"type4_manual_curation_top{n_pairs}.xlsx"

    export_curation_csv(pairs, csv_path)

    exported_md: Optional[Path] = None
    missing_code = 0
    if not args.no_md:
        needed_ids = {p.stage1_pair_id for p in pairs}
        pool_records, pool_found = load_pool_records_by_ids(pool_jsonl, needed_ids)
        if not pool_found:
            print(
                f"[WARNING] File --pool-jsonl tidak ditemukan: {pool_jsonl}. "
                "Markdown tetap dibuat namun blok kode sumber akan ditandai tidak tersedia.",
                file=sys.stderr,
            )
        exported_md, missing_code = export_curation_markdown(
            pairs=pairs,
            pool_records=pool_records,
            min_prob=args.min_prob,
            out_path=md_path,
        )

    exported_xlsx: Optional[Path] = None
    if not args.no_xlsx:
        exported_xlsx = export_curation_xlsx(
            pairs=pairs,
            min_prob=args.min_prob,
            out_path=xlsx_path,
        )

    scope_counts = Counter(p.scope for p in pairs)
    sep = "=" * 78
    sub = "-" * 78
    print(sep)
    print("RINGKASAN EKSPOR TEMPLATE KURASI MANUAL TYPE-4")
    print(sep)
    print(f"Input Pairs CSV     : {pairs_csv.resolve()}")
    print(f"Input Pool JSONL    : {pool_jsonl.resolve()}")
    print(f"Filter clone_prob   : >= {args.min_prob}")
    print(f"Pasangan Lolos      : {n_pairs:,} / {total_input_rows:,}")
    print(sub)
    print("Distribusi Scope Kandidat Kurasi:")
    for scope in SCOPES:
        cnt = scope_counts.get(scope, 0)
        pct = (cnt / n_pairs * 100.0) if n_pairs > 0 else 0.0
        print(f"  {scope:<16}: {cnt:>6,} ({pct:>6.2f}%)")
    if exported_md is not None and missing_code > 0:
        print(f"  [WARNING] Pasangan tanpa kode di pool JSONL: {missing_code:,}")
    print(sub)
    print("File Output:")
    print(f"  CSV Template      : {csv_path}")
    print(f"  Markdown Kode     : {exported_md if exported_md is not None else '(dilewati)'}")
    print(f"  Excel Interaktif  : {exported_xlsx if exported_xlsx is not None else '(dilewati)'}")
    print(sep)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
