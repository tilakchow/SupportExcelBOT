"""Unit and edge-case tests for Fee Sheet Cleaner."""

from __future__ import annotations

import datetime as dt
import io
import time

import openpyxl
import pytest

from core.cleaner import InvalidSheetError, MultipleFeeSheets, SheetNotFoundError, clean_workbook
from tests.make_sample import COLUMNS, build_synthetic_workbook_bytes


def _load_cleaned_ws(cleaned_bytes: bytes) -> openpyxl.worksheet.worksheet.Worksheet:
    wb = openpyxl.load_workbook(io.BytesIO(cleaned_bytes))
    assert wb.sheetnames == ["Sheet1"]
    return wb["Sheet1"]


def test_synthetic_sample_cleaning_rules():
    raw_bytes = build_synthetic_workbook_bytes()
    cleaned_bytes, report = clean_workbook(raw_bytes)
    ws = _load_cleaned_ws(cleaned_bytes)

    headers = [ws.cell(1, c).value for c in range(1, ws.max_column + 1)]
    assert "Year" not in headers
    assert headers == list(COLUMNS[1:])

    # No merged cells and no empty rows remain.
    assert len(ws.merged_cells.ranges) == 0
    assert report["merged_ranges_unmerged"] == 6
    assert report["blank_rows_removed"] == 2
    assert report["rows_before"] == 10
    assert report["rows_after"] == 8
    assert ws.max_row == 9  # 1 header + 8 data rows
    assert ws.freeze_panes == "A2"

    for r in range(2, ws.max_row + 1):
        row_vals = [ws.cell(r, c).value for c in range(1, ws.max_column + 1)]
        assert any(v is not None for v in row_vals)

    # AdmissionNo filled within each block without crossing blocks.
    adms = [ws.cell(r, 1).value for r in range(2, ws.max_row + 1)]
    assert adms == [
        "ADM001", "ADM001", "ADM001",
        "ADM002", "ADM002", "ADM002",
        "ADM003", "ADM003",
    ]
    assert report["unique_students_before"] == 3
    assert report["unique_students_after"] == 3

    # Unmerged ReceiptDate, ModeOfPayment, Remarks propagated to every row of merged ranges.
    assert ws.cell(2, 2).value == dt.datetime(2023, 6, 15)
    assert ws.cell(3, 2).value == dt.datetime(2023, 6, 15)
    assert ws.cell(6, 2).value == dt.datetime(2023, 8, 20)
    assert ws.cell(7, 2).value == dt.datetime(2023, 8, 20)

    assert ws.cell(3, 4).value == "NEFT/RTGS/UPI Payments"
    assert ws.cell(3, 6).value == "UTR 111111 - Initial admission"
    assert ws.cell(6, 4).value == "Cheque"
    assert ws.cell(7, 4).value == "Cheque"
    assert ws.cell(6, 6).value == "Cheque received at campus desk"

    # All ReceiptDate cells are real datetime with dd-mmm-yy number format.
    for r in range(2, ws.max_row + 1):
        date_cell = ws.cell(r, 2)
        assert isinstance(date_cell.value, dt.datetime)
        assert date_cell.number_format == "dd-mmm-yy"

    # FeeHeadName Rule 4 examples.
    fee_heads = [ws.cell(r, 3).value for r in range(2, ws.max_row + 1)]
    assert fee_heads == [
        "Admission Fee",
        "NIOS FEE",
        "TERM FEE 1",
        "TERM FEE 2",
        "TERM FEE 2",
        "Transport",
        "Library Deposit",
        "Lab Charges",
    ]
    assert report["fee_head_changed_count"] == 7

    # Amount total preserved exactly.
    assert report["amounts_match"] is True
    assert report["total_amount_before"] == 116000.0
    assert report["total_amount_after"] == 116000.0

    # Genuine blanks remain blank (AccountNumber, Bank on blank-Bank rows, ChequeNumber on non-cheque rows).
    assert ws.cell(2, 7).value is None  # AccountNumber
    assert ws.cell(2, 8).value is None  # Bank
    assert ws.cell(8, 8).value is None  # Student 3 blank Bank stays blank
    assert ws.cell(5, 8).value == "HDFC Bank"  # Student 2 row 6 had HDFC Bank
    assert ws.cell(5, 9).value == "CHQ98765"
    assert ws.cell(2, 9).value is None


def test_arbitrary_sheet_name():
    raw_bytes = build_synthetic_workbook_bytes(sheet_name="RANDOM SHEET")
    _, report = clean_workbook(raw_bytes)
    assert report["source_sheet_name"] == "RANDOM SHEET"
    assert report["total_amount_after"] == 116000


def test_multiple_sheets_and_unrelated_first_tab():
    wb = openpyxl.Workbook()
    wb.active.title = "UPLOAD FEES"
    wb.active.append(["Notes", "Amount"])
    buf = io.BytesIO()
    wb.save(buf)
    with pytest.raises(SheetNotFoundError) as exc_info:
        clean_workbook(buf.getvalue())
    assert "Row 1" in str(exc_info.value)
    for title, amount in [("April", 100), ("May", 200)]:
        ws = wb.create_sheet(title)
        ws.append(["AdmissionNo", "Amount"])
        ws.append(["A1", amount])
        buf = io.BytesIO()
        wb.save(buf)
        if title == "April":
            assert clean_workbook(buf.getvalue())[1]["source_sheet_name"] == title
    with pytest.raises(MultipleFeeSheets) as choices:
        clean_workbook(buf.getvalue())
    assert choices.value.names == ["April", "May"]
    assert clean_workbook(buf.getvalue(), sheet_name="May")[1]["total_amount_after"] == 200


def test_case_space_insensitive_sheet_and_shuffled_headers():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "  upload   Fees  "
    # Shuffle columns and add extra whitespace / different casing
    shuffled_headers = [
        " amount ", "FEEHEADNAME", "  year ", "Remarks", "admissionno ",
        "receiptdate", "modeofpayment",
    ]
    ws.append(shuffled_headers)
    ws.append([1000, "Term Fee - TERM FEE 1", "2023-24", "Very long " + ("x" * 1200), "S1", "15-Jun-23", "Cash"])
    ws.append([500, "Fine Amount - TERM FEE 2", None, None, None, None, None])
    ws.merge_cells("D2:D3")
    ws.merge_cells("F2:F3")
    ws.merge_cells("G2:G3")

    buf = io.BytesIO()
    wb.save(buf)

    cleaned_bytes, report = clean_workbook(buf.getvalue())
    ws_out = _load_cleaned_ws(cleaned_bytes)

    out_headers = [ws_out.cell(1, c).value for c in range(1, ws_out.max_column + 1)]
    assert out_headers == ["amount", "FEEHEADNAME", "Remarks", "admissionno", "receiptdate", "modeofpayment"]
    assert ws_out.cell(3, 4).value == "S1"
    assert ws_out.cell(3, 5).value == dt.datetime(2023, 6, 15)
    assert ws_out.cell(3, 6).value == "Cash"
    assert ws_out.cell(3, 3).value == "Very long " + ("x" * 1200)
    assert report["total_amount_before"] == 1500.0
    assert report["total_amount_after"] == 1500.0
    assert any("Missing expected column" in w for w in report["warnings"])


def test_ambiguous_and_unparseable_dates_generate_warnings():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "FEES UPLOAD"
    ws.append(["Year", "AdmissionNo", "ReceiptDate", "FeeHeadName", "ModeOfPayment", "Amount", "Remarks"])
    ws.append(["2023-24", "S1", "04/05/2023", "Term Fee - TERM FEE 1", "Cash", 1000, "Ambiguous date"])
    ws.append([None, None, "not-a-date", "NIOS FEE - NIOS FEE", "Cash", 2000, "Bad date"])
    ws.append([None, None, "25/06/2023", "Admission Fee - Admission Fee", "Cash", 3000, "Valid DMY"])

    buf = io.BytesIO()
    wb.save(buf)

    cleaned_bytes, report = clean_workbook(buf.getvalue())
    ws_out = _load_cleaned_ws(cleaned_bytes)

    # Ambiguous and unparseable values are kept as-is.
    assert ws_out.cell(2, 2).value == "04/05/2023"
    assert ws_out.cell(3, 2).value == "not-a-date"
    assert ws_out.cell(4, 2).value == dt.datetime(2023, 6, 25)
    assert any("Ambiguous numeric date" in w for w in report["warnings"])
    assert any("Unparseable date" in w for w in report["warnings"])


def test_optional_bank_details_fill():
    raw_bytes = build_synthetic_workbook_bytes()
    cleaned_bytes, _ = clean_workbook(
        raw_bytes,
        fill_bank_details=True,
        account_number=6001037593,
        bank_name="ICICI Bank",
    )
    ws = _load_cleaned_ws(cleaned_bytes)

    # Row 2 & 3 are NEFT/RTGS/UPI -> filled; Row 4 is Cash -> stays blank.
    assert ws.cell(2, 7).value == 6001037593
    assert ws.cell(2, 8).value == "ICICI Bank"
    assert ws.cell(3, 7).value == 6001037593
    assert ws.cell(4, 7).value is None
    assert ws.cell(4, 8).value is None
    # Row 8 (Student 3 card swipe) -> filled.
    assert ws.cell(8, 7).value == 6001037593
    assert ws.cell(8, 8).value == "ICICI Bank"


def test_header_only_and_empty_inputs():
    with pytest.raises(InvalidSheetError):
        clean_workbook(b"")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "UPLOAD FEES"
    ws.append(list(COLUMNS))
    buf = io.BytesIO()
    wb.save(buf)

    cleaned_bytes, report = clean_workbook(buf.getvalue())
    ws_out = _load_cleaned_ws(cleaned_bytes)
    assert ws_out.max_row == 1
    assert report["rows_before"] == 0
    assert report["rows_after"] == 0
    assert report["amounts_match"] is True


def test_large_workbook_5000_rows_performance():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "UPLOAD FEES"
    ws.append(list(COLUMNS))
    base_date = dt.datetime(2024, 1, 15)
    for idx in range(5200):
        if idx % 10 == 9:
            ws.append([None] * 16)
        else:
            adm = f"STU{idx // 10:04d}" if idx % 10 == 0 else None
            ws.append([
                "2023-2024" if adm else None,
                adm,
                base_date,
                "Term Fee - TERM FEE 1",
                "Cash",
                1000,
                "Regular installment",
                None, None, None, None, None, None, None, None, None,
            ])
    buf = io.BytesIO()
    wb.save(buf)
    payload = buf.getvalue()

    start = time.perf_counter()
    cleaned_bytes, report = clean_workbook(payload)
    elapsed = time.perf_counter() - start

    assert elapsed < 10.0
    assert report["rows_after"] == 4680
    assert report["blank_rows_removed"] == 519
    assert report["amounts_match"] is True
    assert len(cleaned_bytes) > 0
