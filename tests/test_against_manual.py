"""Ground-truth verification against samples/original.xlsx and samples/manual_cleaned.xlsx."""

from __future__ import annotations

import datetime as dt
import io
from pathlib import Path

import openpyxl
import pytest

from core.cleaner import clean_workbook

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "samples"
ORIGINAL_PATH = SAMPLES_DIR / "original.xlsx"
MANUAL_PATH = SAMPLES_DIR / "manual_cleaned.xlsx"


@pytest.mark.skipif(
    not (ORIGINAL_PATH.exists() and MANUAL_PATH.exists()),
    reason="Real sample files not present in samples/",
)
def test_cleaned_output_against_manual_ground_truth():
    """Verify cleaned output against manual_cleaned.xlsx on all shared cells & structure.

    Per user-confirmed STEP 0 decisions:
    - Keep original AdmissionNo codes (do not substitute Enrollment Codes from Contact sheet).
    - Remove only empty rows (retain 0-amount, 'INTERNATIONAL PROCESS FEE -', and stray rows).
    - Apply simple FeeHeadName rule (part after last ' - ').
    - Leave AccountNumber and Bank blank by default.
    """
    orig_bytes = ORIGINAL_PATH.read_bytes()
    cleaned_bytes, report = clean_workbook(orig_bytes)

    wb_actual = openpyxl.load_workbook(io.BytesIO(cleaned_bytes))
    wb_manual = openpyxl.load_workbook(MANUAL_PATH)
    wb_orig = openpyxl.load_workbook(ORIGINAL_PATH)

    # Structural match with manual_cleaned.xlsx
    assert wb_actual.sheetnames == wb_manual.sheetnames == ["Sheet1"]
    ws_actual = wb_actual["Sheet1"]
    ws_manual = wb_manual["Sheet1"]

    actual_headers = [ws_actual.cell(1, c).value for c in range(1, ws_actual.max_column + 1)]
    manual_headers = [ws_manual.cell(1, c).value for c in range(1, ws_manual.max_column + 1)]
    assert actual_headers == manual_headers
    assert len(ws_actual.merged_cells.ranges) == 0

    # No empty rows in cleaned output
    for r in range(2, ws_actual.max_row + 1):
        assert any(ws_actual.cell(r, c).value is not None for c in range(1, ws_actual.max_column + 1))

    # Amount total preserved exactly
    assert report["rows_before"] == 733
    assert report["blank_rows_removed"] == 56
    assert report["rows_after"] == 677
    assert report["amounts_match"] is True
    assert report["total_amount_before"] == 23043500.0
    assert report["total_amount_after"] == 23043500.0
    assert report["unique_students_before"] == 58
    assert report["unique_students_after"] == 58

    # Build Enrollment Code -> AdmissionNo lookup from STUDENT FULL CONTACT DETAILS
    # to align the 605 rows shared with manual_cleaned.xlsx cell by cell.
    ws_contact = wb_orig["STUDENT FULL CONTACT DETAILS "]
    adm_to_enroll: dict[str, int] = {}
    for r in range(3, ws_contact.max_row + 1):
        code = ws_contact.cell(r, 4).value
        enroll = ws_contact.cell(r, 5).value
        if code is not None and enroll is not None:
            adm_to_enroll[str(code).strip()] = int(enroll)

    # Filter actual cleaned rows to the exact 605 rows present in manual_cleaned.xlsx
    # (excluding the 37 Amount==0 rows, 34 INTERNATIONAL PROCESS FEE - rows, and 1 Remarks-only row).
    actual_shared_rows: list[tuple[int, list[object]]] = []
    for r in range(2, ws_actual.max_row + 1):
        vals = [ws_actual.cell(r, c).value for c in range(1, ws_actual.max_column + 1)]
        fhn = vals[2]
        amt = vals[4]
        if fhn is None and amt is None:
            continue
        if amt == 0 or fhn == "INTERNATIONAL PROCESS FEE -":
            continue
        actual_shared_rows.append((r, vals))

    manual_rows = [
        (r, [ws_manual.cell(r, c).value for c in range(1, ws_manual.max_column + 1)])
        for r in range(2, ws_manual.max_row + 1)
    ]

    assert len(actual_shared_rows) == len(manual_rows) == 605

    diffs: list[str] = []
    for (r_act, v_act), (r_man, v_man) in zip(actual_shared_rows, manual_rows):
        expected_enroll = adm_to_enroll[str(v_act[0]).strip()]
        if expected_enroll != v_man[0]:
            diffs.append(f"Row {r_act}/{r_man} AdmissionNo map: {expected_enroll} != {v_man[0]}")
        if not isinstance(v_act[1], dt.datetime) or v_act[1] != v_man[1]:
            diffs.append(f"Row {r_act}/{r_man} ReceiptDate: {v_act[1]!r} != {v_man[1]!r}")
        if v_act[4] != v_man[4]:
            diffs.append(f"Row {r_act}/{r_man} Amount: {v_act[4]!r} != {v_man[4]!r}")
        if v_act[5] != v_man[5]:
            diffs.append(f"Row {r_act}/{r_man} Remarks: {v_act[5]!r} != {v_man[5]!r}")
        # Trailing columns 9..15 (ChequeNumber..SPECIAL REMARKS) stay blank.
        for col_idx in range(8, 15):
            if v_act[col_idx] is not None or v_man[col_idx] is not None:
                diffs.append(
                    f"Row {r_act}/{r_man} Col {col_idx+1}: {v_act[col_idx]!r} != {v_man[col_idx]!r}"
                )

    assert not diffs, "Unexpected cell diffs vs manual_cleaned.xlsx:\n" + "\n".join(diffs[:20])
