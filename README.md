# ExcelBOT

Deterministic, in-memory Python + Streamlit web tool for cleaning school ERP fee-upload Excel sheets (`UPLOAD FEES` / `FEES UPLOAD`).

## Features
- **In-memory processing only**: Uploaded workbooks are never written to disk or sent to any external service.
- **Merged-cell handling first**: Unmerges all merged ranges (`ReceiptDate`, `ModeOfPayment`, `Remarks`, or any other merged range) via `openpyxl` and copies the top-left value into every cell.
- **Block-safe `AdmissionNo` fill**: Propagates `AdmissionNo` downward within each student block without crossing empty separator rows.
- **Safe date parsing**: Converts text dates (`dd/mm/yyyy`, `mm/dd/yyyy`, `dd-mmm-yy`) into true Excel dates formatted as `dd-mmm-yy`, flagging ambiguous or unparseable dates in the validation report.
- **`FeeHeadName` normalization**: Keeps only the text after the last `" - "` (trimmed).
- **Clean output & validation**: Drops `Year` and empty separator rows, preserves `Amount` and genuine blanks, applies blue header styling, centered borders, column widths, freeze panes (`A2`), and verifies `Total Amount` before vs after.
- **Optional bank fill**: Advanced options toggle to optionally populate `AccountNumber` and `Bank` for online/card transfers.

## Project Structure
```text
ExcelBOT/
  core/
    cleaner.py            # clean_workbook(file_bytes) -> (cleaned_bytes, report)
    validators.py         # Date parsing, header validation, amount/report helpers
  ui/
    styles.py             # Offline CSS tokens & dark/light styling
    components.py         # Modular UI cards, banners, KPIs, tabs, error cards
  app.py                  # Streamlit UI entry point
  tests/
    make_sample.py        # Synthetic sample generator
    test_cleaner.py       # Unit & edge-case tests
    test_against_manual.py
  requirements.txt
  README.md
```

## Setup & Run
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Run Tests
```bash
pytest -v
```
