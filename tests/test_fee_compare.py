"""Unit and integration tests for core.fee_compare_logic."""

from __future__ import annotations

import datetime as dt
from io import BytesIO

import openpyxl
from openpyxl.styles import Font, PatternFill
import pytest

from core.fee_compare_logic import MissingColumnsError, compare_workbooks


def _build_main_workbook() -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "MainData"

    headers = [
        "Enrollment ",
        "AdmissionNo",
        "ReceiptDate",
        "FeeHeadName",
        "ModeOfPayment",
        "Amount",
        "Remarks",
    ]
    header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")

    for col_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col_idx, value=h)
        cell.fill = header_fill
        cell.font = header_font

    ws.column_dimensions["A"].width = 18
    ws.column_dimensions["C"].width = 14
    ws.freeze_panes = "A2"

    rows = [
        # Student 1 (E001): AdmissionNo on first row, blank on second
        ("E001", "24S111V0001", dt.date(2024, 9, 4), "I Term Fee", "NEFT/RTGS/UPI Payments", 10500.0, "Paid online"),
        ("E001", None, dt.date(2024, 9, 4), "LATE FEE FINE III -", "Credit / debit card swipe", 500.0, "Card swipe"),
        # Student 2 (E002): Blank on FIRST row, AdmissionNo on SECOND row (must backward-fill, NOT copy E001!)
        ("E002", None, dt.date(2024, 9, 5), "Term Fee 1", "Cash", 55000.0, "First 55k"),
        ("E002", " 24S111V0638 ", dt.date(2024, 9, 5), "TERM I", "Cash", 55000.0, "Second 55k"),
        # Student 3 (E003): Unmatched 0-amount row + unrecognized fee head
        ("E003", "24S111V0999", dt.date(2024, 9, 6), "Special Lab Fee", "Cash", 0.0, "Zero fee"),
    ]

    row_fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    for r_offset, row_vals in enumerate(rows, start=2):
        for c_idx, val in enumerate(row_vals, start=1):
            cell = ws.cell(row=r_offset, column=c_idx, value=val)
            cell.fill = row_fill
            if c_idx == 3:
                cell.number_format = "d-mmm-yy"

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _build_sorted_workbook() -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "SortedReceipts"

    headers = [
        "S.No",
        "Receipt No",
        "Collected By",
        "Admission No",
        "Name",
        "Batch",
        "Branch",
        "User Status",
        "ModeOfPayment",
        "Details",
        "Date Of Receipt",
        "studenttype",
        "Custom TransactionID",
        "RecStatus",
        "TERM I",
        "late fee fine iii",
        "Hostel Deposit",
        "Total",
    ]
    for col_idx, h in enumerate(headers, start=1):
        ws.cell(row=1, column=col_idx, value=h)

    rows = [
        # Matches E001 row 1 ("Online Transfer" == "NEFT/RTGS/UPI Payments", "TERM I" == "I Term Fee")
        (1, "R1", "Staff", "24S111V0001", "Alice", "2024", "BBA", "Active", "Online Transfer", "", "04 Sep 2024", "Reg", "T1", "OK", "10500.00", "NA", "NA", "10500.00"),
        # Matches E001 row 2 ("Creditcard" == "Credit / debit card swipe", "late fee fine iii" == "LATE FEE FINE III -")
        (2, "R2", "Staff", "24S111V0001", "Alice", "2024", "BBA", "Active", "Creditcard", "", "04 Sep 2024", "Reg", "T2", "OK", "NA", "500.00", "NA", "500.00"),
        # Matches ONLY ONE of E002's two 55000 rows (1-to-1)
        (3, "R3", "Staff", "24S111V0638", "Bob", "2024", "BBA", "Active", "Cash", "", "05 Sep 2024", "Reg", "T3", "OK", "55000.00", "NA", "NA", "55000.00"),
        # Extra in Sorted with Hostel Deposit (unrecognized in Main)
        (4, "R4", "Staff", "24S111V0888", "Carol", "2024", "BBA", "Active", "Demand Draft", "", "07 Sep 2024", "Reg", "T4", "OK", "NA", "NA", "2000.00", "2000.00"),
    ]
    for r_offset, row_vals in enumerate(rows, start=2):
        for c_idx, val in enumerate(row_vals, start=1):
            ws.cell(row=r_offset, column=c_idx, value=val)

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def test_compare_workbooks_end_to_end() -> None:
    main_bytes = _build_main_workbook()
    sorted_bytes = _build_sorted_workbook()

    result = compare_workbooks(main_bytes, sorted_bytes)

    assert result.total_main_rows == 5
    assert result.matched_rows_removed == 3
    assert result.remaining_rows == 2

    # Unrecognized names
    assert "Special Lab Fee" in result.unrecognized_fee_heads_main
    assert "Hostel Deposit" in result.unrecognized_fee_heads_sorted
    assert "Demand Draft" in result.unrecognized_modes_sorted

    # Verify output workbook structure, values, and styles
    out_wb = openpyxl.load_workbook(BytesIO(result.output_bytes))
    out_ws = out_wb.active

    assert out_ws.max_row == 3  # 1 header + 2 remaining rows
    assert out_ws.freeze_panes == "A2"
    assert out_ws.column_dimensions["A"].width == 18
    assert out_ws.cell(row=1, column=1).font.bold is True

    # Remaining row 1: second 55k row of E002 with trimmed AdmissionNo
    assert out_ws.cell(row=2, column=1).value == "E002"
    assert out_ws.cell(row=2, column=2).value == "24S111V0638"
    assert out_ws.cell(row=2, column=6).value == 55000.0
    assert out_ws.cell(row=2, column=7).value == "Second 55k"
    assert out_ws.cell(row=2, column=3).number_format == "d-mmm-yy"
    assert out_ws.cell(row=2, column=1).fill.start_color.rgb == "00F8FAFC"

    # Remaining row 2: 0-amount row of E003
    assert out_ws.cell(row=3, column=1).value == "E003"
    assert out_ws.cell(row=3, column=2).value == "24S111V0999"
    assert out_ws.cell(row=3, column=6).value == 0.0
    assert out_ws.cell(row=3, column=7).value == "Zero fee"


def test_missing_required_columns_raises_friendly_error() -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Enrollment", "AdmissionNo"])
    ws.append(["E001", "A1"])
    buf = BytesIO()
    wb.save(buf)

    with pytest.raises(MissingColumnsError, match="Main file is missing required column"):
        compare_workbooks(buf.getvalue(), _build_sorted_workbook())
