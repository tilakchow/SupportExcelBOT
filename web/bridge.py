"""Adapt browser buffers to the existing ExcelBOT entry points."""
import gc
import json
from dataclasses import fields

from core.cleaner import MultipleFeeSheets, clean_workbook
from core.fee_compare_logic import compare_workbooks


def process(job):
    global output
    raw = job.first.to_bytes()
    if job.compare:
        result = compare_workbooks(raw, job.second.to_bytes())
        output = result.output_bytes
        report = {f.name: getattr(result, f.name) for f in fields(result)
                  if f.name != "output_bytes"}
    else:
        account = job.account.strip()
        try:
            output, report = clean_workbook(
                raw, fill_bank_details=job.fill, sheet_name=job.sheet or None,
                account_number=int(account) if account.isdigit() else account or None,
                bank_name=job.bank.strip() or None,
            )
        except MultipleFeeSheets as exc:
            return json.dumps({"choices": exc.names})
    return json.dumps(report, default=str)
