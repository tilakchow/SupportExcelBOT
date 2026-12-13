<div align="center">

# ExcelBOT

**Excel fee tools for school and college ERP teams**

Clean a fee sheet before an ERP upload, or compare two workbooks to find payments that still need review.

[**Open ExcelBOT ↗**](https://supportexcelbot.vercel.app/) &nbsp; · &nbsp; [Fee cleaner](#fee-cleaner) &nbsp; · &nbsp; [Fee compare](#fee-compare) &nbsp; · &nbsp; [Run locally](#run-locally)

[![ExcelBOT fee cleaner with the upload area and an interactive before-and-after example](docs/images/fee-cleaner.png)](https://supportexcelbot.vercel.app/)

</div>

## Try it with sample data

Open [ExcelBOT](https://supportexcelbot.vercel.app/), choose a tool, and select **Try sample**. The app fills in the file inputs so you can explore both workflows without using student records.

| Choose | Run | What to look for |
| --- | --- | --- |
| **Fee cleaner** | Clean workbook | 10 rows become 8 after two blank rows are removed. All 3 students remain and the total stays at **1,16,000**. |
| **Fee compare** | Compare files | 3 of 5 Main rows match. The download contains the **2 remaining rows**. |

> **Where your data goes**
> The browser edition runs Python on your device. Your workbooks stay in browser memory. The Streamlit edition processes files on the machine running Streamlit.

## Fee cleaner

A receipt can span several fee heads. When Excel merges the receipt date or leaves the admission number blank on later rows, the ERP may receive incomplete records. ExcelBOT expands merged cells first, then fills admission numbers within each student block. A blank separator row stops the fill.

1. Choose an `.xlsx` workbook. **Any sheet name works.** ExcelBOT looks for at least two of `AdmissionNo`, `ReceiptDate`, `FeeHeadName`, `ModeOfPayment`, and `Amount` in row 1. If several sheets match, choose which one to clean. [View the sample workbook](web/sample.xlsx).
2. If you need to fill missing bank details for online or card payments, expand **Bank details** and check the account number and bank name.
3. Select **Clean workbook**. Compare the original and cleaned totals, check student counts under **Changes**, and review **Warnings** for missing columns or ambiguous dates.
4. Select **Download cleaned file** to save `<filename>_cleaned.xlsx`.

### What changes in the sheet

| Field | Before | After |
| --- | --- | --- |
| `AdmissionNo` | Blank continuation row below `ADM001` | `ADM001` |
| `ReceiptDate` | `15/06/2023` | `15-Jun-23` as an Excel date |
| `FeeHeadName` | `Term Fee - TERM FEE 1` | `TERM FEE 1` |
| `Amount` | `30000` | `30000` |

The export drops the `Year` column and blank separator rows, styles the header, and freezes the first row. The preview shows up to 20 cleaned rows. Search filters only the preview.

<details>
<summary><strong>View the cleaning report</strong></summary>

![Sample report showing three students, eight cleaned rows and matching totals](docs/images/cleaner-report.png)

</details>

## Fee compare

Use this when one export lists individual fee heads and another groups them by receipt. Choose **Fee compare**, add both files, and select **Compare files**.

| Workbook | Layout | Required headers |
| --- | --- | --- |
| [Main](web/main.xlsx) | One row per fee head | `Enrollment`, `AdmissionNo`, `ReceiptDate`, `FeeHeadName`, `ModeOfPayment`, `Amount` |
| [Sorted](web/sorted.xlsx) | One row per receipt, with fee columns between `RecStatus` and `Total` | `Admission No`, `Date Of Receipt`, `ModeOfPayment`, `RecStatus`, `Total` |

ExcelBOT matches the admission number, receipt date, fee head, payment mode, and amount. It recognizes common name variations and uses each matching payment only once.

**Why two rows remain in the sample**
Main contains two 55,000 payments that match the same term fee after name normalization, but Sorted has only one matching entry. One payment stays in the report alongside a zero-amount lab fee. Review **Unrecognized** for naming differences, then download `<filename>_unmatched.xlsx` to inspect the remaining Main rows in their original formatting.

![Fee compare in dark mode showing five Main rows, three matches and two remaining rows](docs/images/compare-report.png)

## Run locally

Both interfaces call the same [Python processing code](core/). Start from the repository root after cloning.

```bash
git clone https://github.com/tilakchow/SupportExcelBOT.git
cd SupportExcelBOT
```

### Browser edition

Use Node.js 22 or later and Python. The build bundles the Python modules, Pyodide runtime, fonts, and sample workbooks into `web/dist`.

```bash
npm ci --prefix web
npm run build --prefix web
python -m http.server 8844 --bind 127.0.0.1 --directory web/dist
```

Open [localhost:8844](http://127.0.0.1:8844/). Rebuild after editing the web interface or Python modules. See the [Vercel deployment guide](web/README.md#vercel) for hosting settings.

### Streamlit edition

Run these commands in a Python virtual environment.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

### Tests

```bash
python -m pytest -q
```

The suite covers cleaning, validation, and one-to-one payment matching. The optional manual comparison test skips when `samples/original.xlsx` and `samples/manual_cleaned.xlsx` are unavailable. Keep real student workbooks out of version control.

## Code guide

| Area | Where to start |
| --- | --- |
| Workbook cleaning and validation | [cleaner.py](core/cleaner.py) · [validators.py](core/validators.py) |
| Payment matching and aliases | [fee_compare_logic.py](core/fee_compare_logic.py) |
| Browser interface and Python worker | [app.js](web/app.js) · [worker.js](web/worker.js) · [bridge.py](web/bridge.py) |
| Streamlit interface | [app.py](app.py) · [views](views/) · [ui](ui/) |
| Synthetic data and regression tests | [tests](tests/) |
