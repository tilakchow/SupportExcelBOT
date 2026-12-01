"""Synthetic .xlsx test-fixture generator for Fee Sheet Cleaner."""

from __future__ import annotations

import datetime as dt
import io
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

COLUMNS: tuple[str, ...] = (
    "Year",
    "AdmissionNo",
    "ReceiptDate",
    "FeeHeadName",
    "ModeOfPayment",
    "Amount",
    "Remarks",
    "AccountNumber",
    "Bank",
    "ChequeNumber",
    "ChequeDate",
    "BankCharges",
    "DUE AMOUNT",
    "CONCESSION AMOUNT",
    "CONCESSION REMARKS",
    "SPECIAL REMARKS",
)


def build_synthetic_workbook_bytes(
    *,
    sheet_name: str = "UPLOAD FEES",
    extra_sheets: tuple[str, ...] = ("Notes", "Summary"),
) -> bytes:
    """Create an in-memory .xlsx mimicking raw UPLOAD FEES data.

    Contains:
    - 3 students separated by completely empty rows
    - Merged cells across ReceiptDate, ModeOfPayment, and Remarks (2-row and 3-row spans)
    - Text dates (dd/mm/yyyy and dd-mmm-yy) plus real datetime values
    - All 4 Rule-4 FeeHeadName examples plus a FeeHeadName without ' - '
    - A Cheque row (with ChequeNumber & ChequeDate) and blank-Bank rows
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_name

    header_fill = PatternFill(fill_type="solid", fgColor="4472C4", bgColor="4472C4")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    header_align = Alignment(horizontal="center", vertical="center")
    thin = Side(style="thin", color="000000")
    cell_border = Border(left=thin, right=thin, top=thin, bottom=thin)
    data_align = Alignment(horizontal="center", vertical="center")

    for col_idx, col_name in enumerate(COLUMNS, start=1):
        cell = ws.cell(row=1, column=col_idx, value=col_name)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_align
        cell.border = cell_border

    # Row layout:
    # Student 1 (ADM001): rows 2..4 (receipt 1 = rows 2..3 merged; receipt 2 = row 4)
    # Empty separator row: row 5
    # Student 2 (ADM002): rows 6..8 (receipt 3 = rows 6..8 3-row merge, Cheque row on row 6..8)
    # Empty separator row: row 9
    # Student 3 (ADM003): rows 10..11 (blank Bank, text date dd-mmm-yy, no " - " FeeHeadName)
    rows_data = [
        # Row 2
        [
            "2023-2024", "ADM001", "15/06/2023", "Admission Fee - Admission Fee",
            "NEFT/RTGS/UPI Payments", 25000, "UTR 111111 - Initial admission",
            None, None, None, None, None, None, None, None, None,
        ],
        # Row 3 (same receipt as Row 2; ReceiptDate/ModeOfPayment/Remarks merged 2:3)
        [
            None, None, None, "NIOS FEE - NIOS FEE",
            None, 12000, None,
            None, None, None, None, None, None, None, None, None,
        ],
        # Row 4 (second receipt for ADM001; blank AdmissionNo filled within block)
        [
            None, None, dt.datetime(2023, 7, 10), "Term Fee - TERM FEE 1",
            "Cash", 30000, "Cash at counter",
            None, None, None, None, None, None, None, None, None,
        ],
        # Row 5: Empty separator row
        [None] * 16,
        # Row 6: Student 2 (3-row merged receipt with Cheque)
        [
            "2023-2024", "ADM002", "20/08/2023", "Fine Amount - TERM FEE 2",
            "Cheque", 1500, "Cheque received at campus desk",
            None, "HDFC Bank", "CHQ98765", dt.datetime(2023, 8, 22), None, None, None, None, None,
        ],
        # Row 7
        [
            None, None, None, "Term Fee - TERM FEE 2",
            None, 30000, None,
            None, None, None, None, None, None, None, None, None,
        ],
        # Row 8
        [
            None, None, None, "Bus Fee - Transport",
            None, 8500, None,
            None, None, None, None, None, None, None, None, None,
        ],
        # Row 9: Empty separator row
        [None] * 16,
        # Row 10: Student 3 (blank Bank row, dd-mmm-yy string, no ' - ' in FeeHeadName)
        [
            "2023-2024", "ADM003", "05-Sep-23", "Library Deposit",
            "Credit / debit card swipe", 5000, "Card swipe terminal 2",
            None, None, None, None, None, None, None, None, None,
        ],
        # Row 11
        [
            None, None, dt.datetime(2023, 10, 1), "Lab Fee - Science - Lab Charges",
            "Cash", 4000, "Lab fee cash",
            None, None, None, None, None, None, None, None, None,
        ],
    ]

    for row_offset, r_vals in enumerate(rows_data, start=2):
        for col_idx, val in enumerate(r_vals, start=1):
            c = ws.cell(row=row_offset, column=col_idx, value=val)
            c.alignment = data_align
            if not all(v is None for v in r_vals):
                c.border = cell_border

    # Merge ReceiptDate (col 3), ModeOfPayment (col 5), Remarks (col 7) for rows 2:3 and 6:8
    for col_letter in ("C", "E", "G"):
        ws.merge_cells(f"{col_letter}2:{col_letter}3")
        ws.merge_cells(f"{col_letter}6:{col_letter}8")

    for extra_name in extra_sheets:
        extra_ws = wb.create_sheet(title=extra_name)
        extra_ws["A1"] = f"Auxiliary sheet: {extra_name}"

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


if __name__ == "__main__":
    out_path = Path(__file__).resolve().parent / "synthetic_sample.xlsx"
    out_path.write_bytes(build_synthetic_workbook_bytes())
    print(f"Wrote synthetic workbook to {out_path}")
