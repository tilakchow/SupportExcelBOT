"""Pure in-memory workbook cleaner for Fee Sheet Cleaner."""

from __future__ import annotations

import datetime as dt
import io
from copy import copy
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

import openpyxl
from openpyxl.styles import Alignment, Border, Font, NamedStyle, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from core.validators import (
    build_validation_report,
    is_blank,
    normalize_label,
    parse_receipt_date,
    to_decimal,
    validate_headers,
)

FEE_HEADERS = {"admissionno", "receiptdate", "feeheadname", "modeofpayment", "amount"}
ONLINE_PAYMENT_MODES: frozenset[str] = frozenset(
    {
        "neft/rtgs/upi payments",
        "credit / debit card swipe",
        "online transfer",
    }
)

_DEFAULT_HEADER_FILL = PatternFill(
    fill_type="solid", fgColor="4472C4", bgColor="4472C4"
)
_DEFAULT_HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
_DEFAULT_HEADER_ALIGNMENT = Alignment(horizontal="center", vertical="center")
_DEFAULT_DATA_FONT = Font(name="Calibri", size=11)
_DEFAULT_DATA_ALIGNMENT = Alignment(horizontal="center", vertical="center")
_THIN_SIDE = Side(style="thin", color="000000")
_DEFAULT_DATA_BORDER = Border(
    left=_THIN_SIDE, right=_THIN_SIDE, top=_THIN_SIDE, bottom=_THIN_SIDE
)


class SheetNotFoundError(ValueError):
    """Raised when no fee worksheet can be identified."""


class MultipleFeeSheets(ValueError):
    def __init__(self, names: list[str]):
        self.names = names
        super().__init__("Choose which fee sheet to clean.")


class InvalidSheetError(ValueError):
    """Raised when the uploaded file cannot be parsed or lacks a valid header row."""


@dataclass(frozen=True)
class _ColumnStyleTemplate:
    header_font: Font
    header_fill: PatternFill
    header_alignment: Alignment
    header_border: Border
    data_font: Font
    data_alignment: Alignment
    data_border: Border
    width: float | None


def _find_target_sheet_name(sheets: list[Worksheet], selected: str | None) -> str:
    """Identify fee data from row one without relying on tab names or order."""
    candidates = []
    for sheet in sheets:
        headers = {normalize_label(cell.value) for cell in sheet[1]}
        if len(headers & FEE_HEADERS) >= 2:
            candidates.append(sheet)
    populated = [sheet for sheet in candidates if sheet.max_row > 1]
    names = [sheet.title for sheet in (populated or candidates)]
    if selected in names:
        return selected
    if len(names) == 1:
        return names[0]
    if names:
        raise MultipleFeeSheets(names)
    available = ", ".join(repr(s.title) for s in sheets) or "(none)"
    raise SheetNotFoundError(
        "Row 1 needs at least two of AdmissionNo, ReceiptDate, FeeHeadName, ModeOfPayment or Amount. "
        f"Available sheets: {available}"
    )


def _unmerge_sheet_in_place(ws: Worksheet) -> int:
    """Unmerge every merged range on ws and propagate the top-left value to all cells."""
    ranges = list(ws.merged_cells.ranges)
    for cell_range in ranges:
        min_col, min_row, max_col, max_row = cell_range.bounds
        anchor = ws.cell(row=min_row, column=min_col)
        anchor_value = anchor.value
        anchor_num_fmt = anchor.number_format
        anchor_font = copy(anchor.font) if anchor.has_style else None
        anchor_align = copy(anchor.alignment) if anchor.has_style else None
        anchor_fill = copy(anchor.fill) if anchor.has_style else None
        anchor_border = copy(anchor.border) if anchor.has_style else None

        ws.unmerge_cells(str(cell_range))

        for r in range(min_row, max_row + 1):
            for c in range(min_col, max_col + 1):
                if r == min_row and c == min_col:
                    continue
                target = ws.cell(row=r, column=c)
                target.value = anchor_value
                if anchor_num_fmt:
                    target.number_format = anchor_num_fmt
                if anchor_font is not None:
                    target.font = copy(anchor_font)
                if anchor_align is not None:
                    target.alignment = copy(anchor_align)
                if anchor_fill is not None:
                    target.fill = copy(anchor_fill)
                if anchor_border is not None:
                    target.border = copy(anchor_border)
    return len(ranges)


def _clean_fee_head_name(value: Any) -> tuple[Any, bool]:
    """Keep only the text after the last ' - ', trimmed. Return (cleaned, changed)."""
    if not isinstance(value, str):
        return value, False
    if " - " in value:
        cleaned = value.rsplit(" - ", 1)[1].strip()
    else:
        cleaned = value.strip()
    return cleaned, cleaned != value


def _extract_column_style(ws: Worksheet, col_idx: int) -> _ColumnStyleTemplate:
    """Capture header/data visual styling and width from the source column."""
    header_cell = ws.cell(row=1, column=col_idx)
    col_letter = get_column_letter(col_idx)
    dim = ws.column_dimensions.get(col_letter)
    width = dim.width if dim and dim.width is not None else None

    has_header_fill = (
        header_cell.fill is not None and header_cell.fill.fill_type is not None
    )
    header_fill = copy(header_cell.fill) if has_header_fill else copy(_DEFAULT_HEADER_FILL)
    header_font = (
        copy(header_cell.font)
        if header_cell.font and header_cell.font.bold
        else copy(_DEFAULT_HEADER_FONT)
    )
    header_alignment = (
        copy(header_cell.alignment)
        if header_cell.alignment and header_cell.alignment.horizontal
        else copy(_DEFAULT_HEADER_ALIGNMENT)
    )
    header_border = (
        copy(header_cell.border)
        if header_cell.border and any(
            getattr(header_cell.border, side).style
            for side in ("left", "right", "top", "bottom")
            if getattr(header_cell.border, side) is not None
        )
        else copy(_DEFAULT_DATA_BORDER)
    )

    sample_data_cell = ws.cell(row=2, column=col_idx) if ws.max_row >= 2 else None
    data_font = (
        copy(sample_data_cell.font)
        if sample_data_cell is not None and sample_data_cell.font
        else copy(_DEFAULT_DATA_FONT)
    )
    data_alignment = (
        copy(sample_data_cell.alignment)
        if sample_data_cell is not None
        and sample_data_cell.alignment
        and sample_data_cell.alignment.horizontal
        else copy(_DEFAULT_DATA_ALIGNMENT)
    )
    data_border = (
        copy(sample_data_cell.border)
        if sample_data_cell is not None
        and sample_data_cell.border
        and any(
            getattr(sample_data_cell.border, side).style
            for side in ("left", "right", "top", "bottom")
            if getattr(sample_data_cell.border, side) is not None
        )
        else copy(_DEFAULT_DATA_BORDER)
    )

    return _ColumnStyleTemplate(
        header_font=header_font,
        header_fill=header_fill,
        header_alignment=header_alignment,
        header_border=header_border,
        data_font=data_font,
        data_alignment=data_alignment,
        data_border=data_border,
        width=width,
    )


def _format_preview_value(value: Any) -> Any:
    """Convert cell values into clean display values for the UI preview."""
    if isinstance(value, (dt.datetime, dt.date)):
        return value.strftime("%d-%b-%y")
    return value


def clean_workbook(
    file_bytes: bytes,
    *,
    fill_bank_details: bool = False,
    account_number: int | str | None = 6001037593,
    bank_name: str | None = "ICICI Bank",
    date_number_format: str = "dd-mmm-yy",
    sheet_name: str | None = None,
) -> tuple[bytes, dict[str, Any]]:
    """Clean an Excel fee-upload workbook in memory and return (cleaned_bytes, report).

    All processing happens strictly in memory without writing temporary files.
    """
    if not file_bytes:
        raise InvalidSheetError("Uploaded file is empty.")

    try:
        wb = openpyxl.load_workbook(io.BytesIO(file_bytes), data_only=False)
    except Exception as exc:
        raise InvalidSheetError(f"Could not read .xlsx workbook: {exc}") from exc

    target_sheet_name = _find_target_sheet_name(wb.worksheets, sheet_name)
    ws = wb[target_sheet_name]

    if ws.max_row < 1 or ws.max_column < 1:
        raise InvalidSheetError(f"Sheet '{target_sheet_name}' is empty.")

    # Step 0 / Rule 8: Inspect and unmerge ALL merged ranges before any row/column edits.
    merged_ranges_unmerged = _unmerge_sheet_in_place(ws)

    # Trim trailing empty columns in header row.
    raw_headers = [ws.cell(row=1, column=c).value for c in range(1, ws.max_column + 1)]
    last_header_col = 0
    for idx, val in enumerate(raw_headers, start=1):
        if not is_blank(val):
            last_header_col = idx

    if last_header_col == 0:
        raise InvalidSheetError(
            f"Sheet '{target_sheet_name}' has no column headers in row 1."
        )

    raw_headers = raw_headers[:last_header_col]
    warnings: list[str] = validate_headers(raw_headers)

    # Locate columns by normalized header name (never by hardcoded position).
    col_by_norm: dict[str, int] = {}
    for idx, hdr in enumerate(raw_headers):
        norm = normalize_label(hdr)
        if norm and norm not in col_by_norm:
            col_by_norm[norm] = idx

    year_idx = col_by_norm.get("year")
    adm_idx = col_by_norm.get("admissionno")
    date_idx = col_by_norm.get("receiptdate")
    fhn_idx = col_by_norm.get("feeheadname")
    mop_idx = col_by_norm.get("modeofpayment")
    amt_idx = col_by_norm.get("amount")
    acct_idx = col_by_norm.get("accountnumber")
    bank_idx = col_by_norm.get("bank")

    # Output column indices (Rule 1: delete Year column).
    kept_source_indices = [
        idx for idx in range(last_header_col) if idx != year_idx
    ]
    output_headers = [
        str(raw_headers[idx]).strip() if raw_headers[idx] is not None else ""
        for idx in kept_source_indices
    ]
    style_templates = [
        _extract_column_style(ws, idx + 1) for idx in kept_source_indices
    ]

    # Single-pass fast read of all rows below row 1 using iter_rows(values_only=True).
    all_data_rows = list(
        ws.iter_rows(
            min_row=2,
            max_row=ws.max_row,
            min_col=1,
            max_col=last_header_col,
            values_only=True,
        )
    )
    rows_before = len(all_data_rows)

    blank_rows_removed = 0
    fee_head_changed_count = 0
    total_amount_before = Decimal("0")
    total_amount_after = Decimal("0")
    unique_students_before: set[str] = set()
    unique_students_after: set[str] = set()

    cleaned_rows: list[list[Any]] = []
    current_adm: Any = None

    for offset, row_tuple in enumerate(all_data_rows):
        excel_row_num = offset + 2
        row = list(row_tuple)

        # Rule 7: Remove fully empty rows and break current student block.
        if all(is_blank(cell_val) for cell_val in row):
            blank_rows_removed += 1
            current_adm = None
            continue

        # Collect pre-cleaning stats.
        if adm_idx is not None and not is_blank(row[adm_idx]):
            adm_val = row[adm_idx]
            adm_key = str(adm_val).strip()
            unique_students_before.add(adm_key)

        if amt_idx is not None and not is_blank(row[amt_idx]):
            amt_dec = to_decimal(row[amt_idx])
            if amt_dec is not None:
                total_amount_before += amt_dec
            else:
                warnings.append(
                    f"Row {excel_row_num}: Non-numeric Amount {row[amt_idx]!r} kept as-is"
                )

        # Rule 2: Fill blank AdmissionNo within the same student block only.
        if adm_idx is not None:
            if not is_blank(row[adm_idx]):
                if isinstance(row[adm_idx], str):
                    row[adm_idx] = row[adm_idx].strip()
                current_adm = row[adm_idx]
            elif current_adm is not None:
                row[adm_idx] = current_adm
            else:
                warnings.append(
                    f"Row {excel_row_num}: AdmissionNo is still blank after block fill"
                )

            if not is_blank(row[adm_idx]):
                unique_students_after.add(str(row[adm_idx]).strip())

        # Warn on incomplete/stray rows (e.g., Remarks-only row with missing fee fields).
        if (
            date_idx is not None
            and fhn_idx is not None
            and amt_idx is not None
            and is_blank(row[date_idx])
            and is_blank(row[fhn_idx])
            and is_blank(row[amt_idx])
        ):
            warnings.append(
                f"Row {excel_row_num}: Incomplete fee row (ReceiptDate, FeeHeadName, and Amount are all blank)"
            )

        # Rule 3: ReceiptDate parsing into real datetime.
        if date_idx is not None and not is_blank(row[date_idx]):
            parsed_date, date_warning = parse_receipt_date(row[date_idx])
            row[date_idx] = parsed_date
            if date_warning:
                warnings.append(f"Row {excel_row_num}: {date_warning}")

        # Rule 4: FeeHeadName keep only part after last ' - '.
        if fhn_idx is not None and not is_blank(row[fhn_idx]):
            cleaned_fhn, changed = _clean_fee_head_name(row[fhn_idx])
            row[fhn_idx] = cleaned_fhn
            if changed:
                fee_head_changed_count += 1

        # Optional: Fill AccountNumber & Bank for non-Cash online transfers if enabled.
        if fill_bank_details and mop_idx is not None and not is_blank(row[mop_idx]):
            if normalize_label(row[mop_idx]) in ONLINE_PAYMENT_MODES:
                if acct_idx is not None and is_blank(row[acct_idx]) and not is_blank(account_number):
                    row[acct_idx] = account_number
                if bank_idx is not None and is_blank(row[bank_idx]) and not is_blank(bank_name):
                    row[bank_idx] = bank_name

        # Collect post-cleaning Amount total (Rule: never modify Amount).
        if amt_idx is not None and not is_blank(row[amt_idx]):
            amt_dec = to_decimal(row[amt_idx])
            if amt_dec is not None:
                total_amount_after += amt_dec

        cleaned_rows.append([row[idx] for idx in kept_source_indices])

    # Build output workbook containing only the single cleaned sheet ('Sheet1').
    out_wb = openpyxl.Workbook()
    out_ws = out_wb.active
    out_ws.title = "Sheet1"
    out_ws.freeze_panes = "A2"

    # Write styled header row.
    for out_col_idx, (hdr_text, tmpl) in enumerate(
        zip(output_headers, style_templates), start=1
    ):
        cell = out_ws.cell(row=1, column=out_col_idx, value=hdr_text)
        cell.font = copy(tmpl.header_font)
        cell.fill = copy(tmpl.header_fill)
        cell.alignment = copy(tmpl.header_alignment)
        cell.border = copy(tmpl.header_border)

        col_letter = get_column_letter(out_col_idx)
        if tmpl.width is not None:
            out_ws.column_dimensions[col_letter].width = tmpl.width
        else:
            out_ws.column_dimensions[col_letter].width = max(len(hdr_text) + 4, 12)

    out_date_idx = (
        kept_source_indices.index(date_idx) if date_idx in kept_source_indices else None
    )

    # Register one NamedStyle per output column so large sheets write in O(N) without per-cell copies.
    col_style_names: list[str] = []
    for out_col_idx, tmpl in enumerate(style_templates, start=1):
        style_name = f"fee_col_{out_col_idx}"
        num_fmt = date_number_format if (out_col_idx - 1) == out_date_idx else "General"
        out_wb.add_named_style(
            NamedStyle(
                name=style_name,
                font=copy(tmpl.data_font),
                alignment=copy(tmpl.data_alignment),
                border=copy(tmpl.data_border),
                number_format=num_fmt,
            )
        )
        col_style_names.append(style_name)

    # Write cleaned rows with consistent alignment, borders, and date format.
    for out_row_idx, row_values in enumerate(cleaned_rows, start=2):
        for out_col_idx, (val, style_name) in enumerate(
            zip(row_values, col_style_names), start=1
        ):
            cell = out_ws.cell(row=out_row_idx, column=out_col_idx, value=val)
            cell.style = style_name

    out_buffer = io.BytesIO()
    out_wb.save(out_buffer)
    cleaned_bytes = out_buffer.getvalue()

    preview_rows = [
        {
            col_name: _format_preview_value(val)
            for col_name, val in zip(output_headers, row_vals)
        }
        for row_vals in cleaned_rows[:20]
    ]

    report = build_validation_report(
        source_sheet_name=target_sheet_name,
        rows_before=rows_before,
        rows_after=len(cleaned_rows),
        blank_rows_removed=blank_rows_removed,
        merged_ranges_unmerged=merged_ranges_unmerged,
        total_amount_before=total_amount_before,
        total_amount_after=total_amount_after,
        unique_students_before=len(unique_students_before),
        unique_students_after=len(unique_students_after),
        fee_head_changed_count=fee_head_changed_count,
        warnings=warnings,
        output_columns=output_headers,
        preview_rows=preview_rows,
    )
    return cleaned_bytes, report
