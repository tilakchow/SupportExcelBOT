"""Fee Compare logic — isolated module used only by views/fee_compare.py."""

from __future__ import annotations

import datetime as dt
import re
from collections import Counter
from copy import copy
from dataclasses import dataclass
from io import BytesIO
from typing import Any

import openpyxl
from openpyxl.cell.cell import Cell
from openpyxl.worksheet.worksheet import Worksheet

# ---------------------------------------------------------------------------
# Editable Alias Dictionaries
# ---------------------------------------------------------------------------
# Keys and values are compared after text & Roman-numeral normalization,
# so you can write readable names here and they will still match cleanly.

FEEHEAD_ALIASES: dict[str, str] = {
    "term fee 1": "term fee 1",
    "1 term fee": "term fee 1",
    "term 1": "term fee 1",
    "term fee 2": "term fee 2",
    "2 term fee": "term fee 2",
    "term 2": "term fee 2",
    "term fee 3": "term fee 3",
    "3 term fee": "term fee 3",
    "term 3": "term fee 3",
    "term fee 4": "term fee 4",
    "4 term fee": "term fee 4",
    "term 4": "term fee 4",
}

MODE_ALIASES: dict[str, str] = {
    "neft/rtgs/upi payments": "online transfer",
    "online transfer": "online transfer",
    "online payment": "online transfer",
    "credit / debit card swipe": "creditcard",
    "creditcard": "creditcard",
    "cash": "cash",
    "cheque": "cheque",
}

# ---------------------------------------------------------------------------
# Constants & Errors
# ---------------------------------------------------------------------------

_ROMAN_TO_DIGIT: dict[str, str] = {
    "i": "1",
    "ii": "2",
    "iii": "3",
    "iv": "4",
    "v": "5",
    "vi": "6",
    "vii": "7",
    "viii": "8",
    "ix": "9",
    "x": "10",
    "xi": "11",
    "xii": "12",
}

_MAIN_REQUIRED_HEADERS = (
    "enrollment",
    "admissionno",
    "receiptdate",
    "feeheadname",
    "modeofpayment",
    "amount",
)

_SORTED_REQUIRED_HEADERS = (
    "admission no",
    "date of receipt",
    "modeofpayment",
    "recstatus",
    "total",
)

_PUNCT_RE = re.compile(r"[^\w\s]")
_SPACE_RE = re.compile(r"\s+")
_ROMAN_TOKEN_RE = re.compile(r"\b(" + "|".join(_ROMAN_TO_DIGIT.keys()) + r")\b")


class MissingColumnsError(ValueError):
    """Raised when an uploaded workbook is missing required header columns."""


@dataclass
class CompareResult:
    """Result returned by compare_workbooks()."""

    output_bytes: bytes
    total_main_rows: int
    matched_rows_removed: int
    remaining_rows: int
    preview_rows: list[dict[str, Any]]
    unrecognized_fee_heads_main: list[str]
    unrecognized_fee_heads_sorted: list[str]
    unrecognized_modes_main: list[str]
    unrecognized_modes_sorted: list[str]


# ---------------------------------------------------------------------------
# Normalization Helpers
# ---------------------------------------------------------------------------


def _normalize_header(val: Any) -> str:
    if val is None:
        return ""
    return _SPACE_RE.sub(" ", str(val).strip().lower())


def _normalize_text(val: Any) -> str:
    if val is None:
        return ""
    text = str(val).strip().lower()
    text = _PUNCT_RE.sub(" ", text)
    text = _SPACE_RE.sub(" ", text).strip()
    return text


def _replace_romans(text: str) -> str:
    return _ROMAN_TOKEN_RE.sub(lambda m: _ROMAN_TO_DIGIT[m.group(1)], text)


def _build_normalized_feehead_map() -> dict[str, str]:
    mapping: dict[str, str] = {}
    for k, v in FEEHEAD_ALIASES.items():
        nk = _replace_romans(_normalize_text(k))
        nv = _replace_romans(_normalize_text(v))
        if nk:
            mapping[nk] = nv
    return mapping


def _build_normalized_mode_map() -> dict[str, str]:
    mapping: dict[str, str] = {}
    for k, v in MODE_ALIASES.items():
        nk = _normalize_text(k)
        nv = _normalize_text(v)
        if nk:
            mapping[nk] = nv
    return mapping


def _normalize_fee_head(val: Any, alias_map: dict[str, str]) -> str:
    norm = _replace_romans(_normalize_text(val))
    return alias_map.get(norm, norm)


def _normalize_mode(val: Any, alias_map: dict[str, str]) -> str:
    norm = _normalize_text(val)
    return alias_map.get(norm, norm)


def _normalize_admission_no(val: Any) -> str:
    if val is None:
        return ""
    if isinstance(val, float) and val.is_integer():
        return str(int(val))
    return str(val).strip()


def _trim_cell_value(val: Any) -> Any:
    if isinstance(val, str):
        return val.strip()
    return val


def _is_blank(val: Any) -> bool:
    if val is None:
        return True
    if isinstance(val, str) and not val.strip():
        return True
    return False


def _parse_date(val: Any) -> dt.date | None:
    if val is None:
        return None
    if isinstance(val, dt.datetime):
        return val.date()
    if isinstance(val, dt.date):
        return val
    text = str(val).strip()
    if not text:
        return None
    for fmt in (
        "%d %b %Y",
        "%d-%b-%Y",
        "%d-%b-%y",
        "%d %B %Y",
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%m/%d/%Y",
    ):
        try:
            return dt.datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def _parse_amount(val: Any) -> float | None:
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return round(float(val), 2)
    text = str(val).strip().replace(",", "")
    if not text or text.upper() == "NA":
        return None
    try:
        return round(float(text), 2)
    except ValueError:
        return None


# ---------------------------------------------------------------------------
# Header & Sheet Detection
# ---------------------------------------------------------------------------


def _find_header_row(ws: Worksheet, required_headers: tuple[str, ...], max_scan_rows: int = 10) -> tuple[int, dict[str, int]]:
    """Find the header row index (1-based) and map normalized header -> 1-based col index."""
    best_row_idx = 1
    best_map: dict[str, int] = {}
    best_hits = -1

    limit = min(ws.max_row or 1, max_scan_rows)
    for row_idx in range(1, limit + 1):
        col_map: dict[str, int] = {}
        for col_idx in range(1, (ws.max_column or 0) + 1):
            norm = _normalize_header(ws.cell(row=row_idx, column=col_idx).value)
            if norm and norm not in col_map:
                col_map[norm] = col_idx
        hits = sum(1 for req in required_headers if req in col_map)
        if hits > best_hits:
            best_hits = hits
            best_row_idx = row_idx
            best_map = col_map
        if hits == len(required_headers):
            return row_idx, col_map

    return best_row_idx, best_map


def _select_worksheet(
    wb: openpyxl.Workbook,
    required_headers: tuple[str, ...],
    file_label: str,
) -> tuple[Worksheet, int, dict[str, int]]:
    """Pick the sheet containing the required headers, or raise MissingColumnsError."""
    best_ws: Worksheet | None = None
    best_row = 1
    best_map: dict[str, int] = {}
    best_hits = -1

    for name in wb.sheetnames:
        ws = wb[name]
        row_idx, col_map = _find_header_row(ws, required_headers)
        hits = sum(1 for req in required_headers if req in col_map)
        if hits == len(required_headers):
            return ws, row_idx, col_map
        if hits > best_hits:
            best_hits = hits
            best_ws = ws
            best_row = row_idx
            best_map = col_map

    missing = [req for req in required_headers if req not in best_map]
    raise MissingColumnsError(
        f"{file_label} is missing required column(s): {', '.join(missing)}."
    )


# ---------------------------------------------------------------------------
# Style Copying Helper
# ---------------------------------------------------------------------------


def _copy_cell_style(src: Cell, dst: Cell) -> None:
    if src.has_style:
        dst.font = copy(src.font)
        dst.fill = copy(src.fill)
        dst.border = copy(src.border)
        dst.alignment = copy(src.alignment)
        dst.number_format = src.number_format
        dst.protection = copy(src.protection)


# ---------------------------------------------------------------------------
# Core Comparison Pipeline
# ---------------------------------------------------------------------------


def compare_workbooks(main_bytes: bytes, sorted_bytes: bytes) -> CompareResult:
    """Compare MAIN (long) and SORTED (wide) fee workbooks and return unmatched MAIN rows."""
    feehead_alias_map = _build_normalized_feehead_map()
    mode_alias_map = _build_normalized_mode_map()

    # Load SORTED workbook (read_only=True is fast and safe)
    sorted_wb = openpyxl.load_workbook(BytesIO(sorted_bytes), data_only=True)
    sorted_ws, sorted_hdr_row, sorted_cols = _select_worksheet(
        sorted_wb, _SORTED_REQUIRED_HEADERS, "Sorted file"
    )

    recstatus_col = sorted_cols["recstatus"]
    total_col = sorted_cols["total"]
    if total_col <= recstatus_col + 1:
        raise MissingColumnsError(
            "Sorted file has no fee head columns between 'RecStatus' and 'Total'."
        )

    # Dynamic fee head columns between RecStatus and Total
    sorted_fee_cols: list[tuple[int, str]] = []
    for col_idx in range(recstatus_col + 1, total_col):
        raw_hdr = sorted_ws.cell(row=sorted_hdr_row, column=col_idx).value
        if raw_hdr is not None and str(raw_hdr).strip():
            sorted_fee_cols.append((col_idx, str(raw_hdr).strip()))

    if not sorted_fee_cols:
        raise MissingColumnsError(
            "Sorted file has no named fee head columns between 'RecStatus' and 'Total'."
        )

    # STEP 2: Convert SORTED to long format & build 1-to-1 Counter
    sorted_key_counts: Counter[tuple[str, dt.date | None, str, str, float | None]] = Counter()
    sorted_raw_feeheads: set[str] = set()
    sorted_raw_modes: set[str] = set()

    adm_col_s = sorted_cols["admission no"]
    date_col_s = sorted_cols["date of receipt"]
    mode_col_s = sorted_cols["modeofpayment"]

    for r_idx in range(sorted_hdr_row + 1, (sorted_ws.max_row or 0) + 1):
        row_adm = _normalize_admission_no(sorted_ws.cell(row=r_idx, column=adm_col_s).value)
        row_date = _parse_date(sorted_ws.cell(row=r_idx, column=date_col_s).value)
        row_mode_raw = sorted_ws.cell(row=r_idx, column=mode_col_s).value
        row_mode_norm = _normalize_mode(row_mode_raw, mode_alias_map)

        # Skip completely empty trailing rows
        if not row_adm and row_date is None and _is_blank(row_mode_raw):
            continue

        for col_idx, fee_name in sorted_fee_cols:
            cell_val = sorted_ws.cell(row=r_idx, column=col_idx).value
            if _is_blank(cell_val):
                continue
            if isinstance(cell_val, str) and cell_val.strip().upper() == "NA":
                continue
            amt = _parse_amount(cell_val)
            if amt is None:
                continue

            sorted_raw_feeheads.add(fee_name)
            if not _is_blank(row_mode_raw):
                sorted_raw_modes.add(str(row_mode_raw).strip())

            fee_norm = _normalize_fee_head(fee_name, feehead_alias_map)
            key = (row_adm, row_date, fee_norm, row_mode_norm, amt)
            sorted_key_counts[key] += 1

    # Load MAIN workbook (keep styles intact)
    main_wb = openpyxl.load_workbook(BytesIO(main_bytes), data_only=False)
    main_ws, main_hdr_row, main_cols = _select_worksheet(
        main_wb, _MAIN_REQUIRED_HEADERS, "Main file"
    )

    enroll_col = main_cols["enrollment"]
    adm_col_m = main_cols["admissionno"]
    date_col_m = main_cols["receiptdate"]
    fee_col_m = main_cols["feeheadname"]
    mode_col_m = main_cols["modeofpayment"]
    amt_col_m = main_cols["amount"]

    max_col = main_ws.max_column or len(main_cols)
    max_row = main_ws.max_row or main_hdr_row

    # Collect non-empty MAIN data rows
    data_row_indices: list[int] = []
    for r_idx in range(main_hdr_row + 1, max_row + 1):
        has_any = any(
            not _is_blank(main_ws.cell(row=r_idx, column=c).value)
            for c in range(1, max_col + 1)
        )
        if has_any:
            data_row_indices.append(r_idx)

    # STEP 1: Group by Enrollment -> forward fill then backward fill AdmissionNo
    filled_adm_by_row: dict[int, Any] = {}
    enrollment_groups: dict[str, list[int]] = {}

    for r_idx in data_row_indices:
        raw_adm = main_ws.cell(row=r_idx, column=adm_col_m).value
        trimmed_adm = _trim_cell_value(raw_adm)
        filled_adm_by_row[r_idx] = None if _is_blank(trimmed_adm) else trimmed_adm

        raw_enroll = main_ws.cell(row=r_idx, column=enroll_col).value
        enroll_key = _normalize_admission_no(raw_enroll)
        if enroll_key:
            enrollment_groups.setdefault(enroll_key, []).append(r_idx)

    for group_rows in enrollment_groups.values():
        # Forward fill within enrollment group
        last_seen: Any = None
        for r_idx in group_rows:
            val = filled_adm_by_row[r_idx]
            if val is not None:
                last_seen = val
            elif last_seen is not None:
                filled_adm_by_row[r_idx] = last_seen

        # Backward fill within enrollment group
        next_seen: Any = None
        for r_idx in reversed(group_rows):
            val = filled_adm_by_row[r_idx]
            if val is not None:
                next_seen = val
            elif next_seen is not None:
                filled_adm_by_row[r_idx] = next_seen

    # STEP 3: Compare 1-to-1 in original MAIN order
    kept_row_indices: list[int] = []
    matched_count = 0
    main_raw_feeheads: set[str] = set()
    main_raw_modes: set[str] = set()

    for r_idx in data_row_indices:
        adm_norm = _normalize_admission_no(filled_adm_by_row[r_idx])
        date_norm = _parse_date(main_ws.cell(row=r_idx, column=date_col_m).value)
        fee_raw = main_ws.cell(row=r_idx, column=fee_col_m).value
        mode_raw = main_ws.cell(row=r_idx, column=mode_col_m).value
        amt_norm = _parse_amount(main_ws.cell(row=r_idx, column=amt_col_m).value)

        if not _is_blank(fee_raw):
            main_raw_feeheads.add(str(fee_raw).strip())
        if not _is_blank(mode_raw):
            main_raw_modes.add(str(mode_raw).strip())

        fee_norm = _normalize_fee_head(fee_raw, feehead_alias_map)
        mode_norm = _normalize_mode(mode_raw, mode_alias_map)
        key = (adm_norm, date_norm, fee_norm, mode_norm, amt_norm)

        if sorted_key_counts.get(key, 0) > 0:
            sorted_key_counts[key] -= 1
            matched_count += 1
        else:
            kept_row_indices.append(r_idx)

    # Unrecognized names report (present in only one file and not in alias dicts)
    main_norm_feeheads = {_normalize_fee_head(n, feehead_alias_map) for n in main_raw_feeheads}
    sorted_norm_feeheads = {_normalize_fee_head(n, feehead_alias_map) for n in sorted_raw_feeheads}

    unrecognized_fee_heads_main = sorted(
        name
        for name in main_raw_feeheads
        if _normalize_fee_head(name, feehead_alias_map) not in sorted_norm_feeheads
        and _replace_romans(_normalize_text(name)) not in feehead_alias_map
    )
    unrecognized_fee_heads_sorted = sorted(
        name
        for name in sorted_raw_feeheads
        if _normalize_fee_head(name, feehead_alias_map) not in main_norm_feeheads
        and _replace_romans(_normalize_text(name)) not in feehead_alias_map
    )

    main_norm_modes = {_normalize_mode(n, mode_alias_map) for n in main_raw_modes}
    sorted_norm_modes = {_normalize_mode(n, mode_alias_map) for n in sorted_raw_modes}

    unrecognized_modes_main = sorted(
        name
        for name in main_raw_modes
        if _normalize_mode(name, mode_alias_map) not in sorted_norm_modes
        and _normalize_text(name) not in mode_alias_map
    )
    unrecognized_modes_sorted = sorted(
        name
        for name in sorted_raw_modes
        if _normalize_mode(name, mode_alias_map) not in main_norm_modes
        and _normalize_text(name) not in mode_alias_map
    )

    # STEP 4: Build output workbook preserving MAIN headers, styles, widths, freeze panes
    # Snapshot kept rows (values + style cells) before overwriting rows in-place
    kept_snapshots: list[tuple[float | None, list[tuple[Any, Cell]]]] = []
    for r_idx in kept_row_indices:
        row_height = main_ws.row_dimensions[r_idx].height
        row_cells: list[tuple[Any, Cell]] = []
        for c_idx in range(1, max_col + 1):
            src_cell = main_ws.cell(row=r_idx, column=c_idx)
            val = filled_adm_by_row[r_idx] if c_idx == adm_col_m else src_cell.value
            row_cells.append((val, src_cell))
        kept_snapshots.append((row_height, row_cells))

    # Capture preview rows (first 50)
    header_labels = [
        str(main_ws.cell(row=main_hdr_row, column=c).value or f"Col_{c}").strip()
        for c in range(1, max_col + 1)
    ]
    preview_rows: list[dict[str, Any]] = []
    for _, row_cells in kept_snapshots[:50]:
        preview_rows.append(
            {header_labels[i]: row_cells[i][0] for i in range(max_col)}
        )

    # Write kept rows consecutively starting right below main_hdr_row
    # (Copy styles into a temporary snapshot or write into a cloned sheet?
    # Note: since kept_row_indices are strictly >= target row index, writing
    # top-to-bottom never overwrites a source cell we haven't read yet,
    # EXCEPT src_cell references live cells! So copy style attributes first.)
    styled_snapshots: list[tuple[float | None, list[tuple[Any, dict[str, Any]]]]] = []
    for row_height, row_cells in kept_snapshots:
        styled_row: list[tuple[Any, dict[str, Any]]] = []
        for val, src_cell in row_cells:
            style_dict = {
                "has_style": src_cell.has_style,
                "font": copy(src_cell.font) if src_cell.has_style else None,
                "fill": copy(src_cell.fill) if src_cell.has_style else None,
                "border": copy(src_cell.border) if src_cell.has_style else None,
                "alignment": copy(src_cell.alignment) if src_cell.has_style else None,
                "number_format": src_cell.number_format if src_cell.has_style else "General",
                "protection": copy(src_cell.protection) if src_cell.has_style else None,
            }
            styled_row.append((val, style_dict))
        styled_snapshots.append((row_height, styled_row))

    write_start = main_hdr_row + 1
    for offset, (row_height, styled_row) in enumerate(styled_snapshots):
        target_r = write_start + offset
        if row_height is not None:
            main_ws.row_dimensions[target_r].height = row_height
        for c_idx, (val, st_dict) in enumerate(styled_row, start=1):
            dst = main_ws.cell(row=target_r, column=c_idx, value=val)
            if st_dict["has_style"]:
                dst.font = st_dict["font"]
                dst.fill = st_dict["fill"]
                dst.border = st_dict["border"]
                dst.alignment = st_dict["alignment"]
                dst.number_format = st_dict["number_format"]
                dst.protection = st_dict["protection"]

    # Delete leftover rows below the kept rows
    first_unused_row = write_start + len(styled_snapshots)
    if max_row >= first_unused_row:
        main_ws.delete_rows(first_unused_row, max_row - first_unused_row + 1)

    out_buf = BytesIO()
    main_wb.save(out_buf)
    out_buf.seek(0)

    return CompareResult(
        output_bytes=out_buf.getvalue(),
        total_main_rows=len(data_row_indices),
        matched_rows_removed=matched_count,
        remaining_rows=len(kept_row_indices),
        preview_rows=preview_rows,
        unrecognized_fee_heads_main=unrecognized_fee_heads_main,
        unrecognized_fee_heads_sorted=unrecognized_fee_heads_sorted,
        unrecognized_modes_main=unrecognized_modes_main,
        unrecognized_modes_sorted=unrecognized_modes_sorted,
    )
