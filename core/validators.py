"""Validation and date/amount helpers for Fee Sheet Cleaner."""

from __future__ import annotations

import datetime as dt
import re
from decimal import Decimal, InvalidOperation
from typing import Any

EXPECTED_HEADERS: tuple[str, ...] = (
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

# Month-name date formats that are never day/month ambiguous.
_NAMED_DATE_FORMATS: tuple[str, ...] = (
    "%d-%b-%y",
    "%d-%b-%Y",
    "%d %b %y",
    "%d %b %Y",
    "%d-%B-%y",
    "%d-%B-%Y",
    "%d %B %y",
    "%d %B %Y",
    "%b %d, %Y",
    "%B %d, %Y",
)

_ISO_DATE_RE = re.compile(r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})$")
_NUMERIC_DATE_RE = re.compile(r"^(\d{1,2})([-/])(\d{1,2})\2(\d{2}|\d{4})$")


def normalize_label(value: Any) -> str:
    """Normalize sheet names and column headers for case- and space-insensitive matching."""
    if value is None:
        return ""
    return " ".join(str(value).strip().lower().split())


def is_blank(value: Any) -> bool:
    """Return True when a cell value is None or whitespace-only."""
    if value is None:
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    return False


def to_decimal(value: Any) -> Decimal | None:
    """Convert a numeric cell value to Decimal, returning None for blanks or non-numbers."""
    if is_blank(value) or isinstance(value, bool):
        return None
    if isinstance(value, Decimal):
        return value
    if isinstance(value, (int, float)):
        return Decimal(str(value))
    if isinstance(value, str):
        cleaned = value.strip().replace(",", "")
        try:
            return Decimal(cleaned)
        except InvalidOperation:
            return None
    return None


def _expand_two_digit_year(year: int) -> int:
    """Convert a 2-digit year (00-99) using Excel's 1930-2029 pivot rule."""
    if year < 100:
        return 2000 + year if year <= 29 else 1900 + year
    return year


def parse_receipt_date(value: Any) -> tuple[dt.datetime | Any, str | None]:
    """Parse a ReceiptDate value into a datetime without guessing ambiguous numeric dates.

    Returns (parsed_or_original_value, warning_reason_or_None).
    """
    if is_blank(value):
        return None, None

    if isinstance(value, dt.datetime):
        return value.replace(hour=0, minute=0, second=0, microsecond=0), None

    if isinstance(value, dt.date):
        return dt.datetime(value.year, value.month, value.day), None

    if not isinstance(value, str):
        return value, f"Non-date value {value!r} kept as-is"

    text = " ".join(value.strip().split())

    for fmt in _NAMED_DATE_FORMATS:
        try:
            parsed = dt.datetime.strptime(text, fmt)
            return parsed, None
        except ValueError:
            continue

    iso_match = _ISO_DATE_RE.match(text)
    if iso_match:
        year, month, day = (int(g) for g in iso_match.groups())
        try:
            return dt.datetime(year, month, day), None
        except ValueError:
            return value, f"Invalid ISO date {value!r} kept as-is"

    num_match = _NUMERIC_DATE_RE.match(text)
    if num_match:
        part1 = int(num_match.group(1))
        part2 = int(num_match.group(3))
        year = _expand_two_digit_year(int(num_match.group(4)))

        if part1 > 12 and part2 <= 12:
            # Unambiguous dd/mm/yyyy
            day, month = part1, part2
        elif part2 > 12 and part1 <= 12:
            # Unambiguous mm/dd/yyyy
            month, day = part1, part2
        elif part1 == part2 and 1 <= part1 <= 12:
            # Both components equal (e.g. 05/05/2023)
            day = month = part1
        elif 1 <= part1 <= 12 and 1 <= part2 <= 12:
            return (
                value,
                f"Ambiguous numeric date {value!r} (could be dd/mm or mm/dd); kept as-is",
            )
        else:
            return value, f"Out-of-range date {value!r} kept as-is"

        try:
            return dt.datetime(year, month, day), None
        except ValueError:
            return value, f"Invalid calendar date {value!r} kept as-is"

    return value, f"Unparseable date {value!r} kept as-is"


def validate_headers(raw_headers: list[Any]) -> list[str]:
    """Return warning strings for any expected columns missing from the input sheet."""
    present = {normalize_label(h) for h in raw_headers if not is_blank(h)}
    warnings: list[str] = []
    for expected in EXPECTED_HEADERS:
        if normalize_label(expected) not in present:
            warnings.append(f"Missing expected column: '{expected}'")
    return warnings


def build_validation_report(
    *,
    source_sheet_name: str,
    rows_before: int,
    rows_after: int,
    blank_rows_removed: int,
    merged_ranges_unmerged: int,
    total_amount_before: Decimal,
    total_amount_after: Decimal,
    unique_students_before: int,
    unique_students_after: int,
    fee_head_changed_count: int,
    warnings: list[str],
    output_columns: list[str],
    preview_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    """Build a JSON-serializable validation report dictionary."""
    amounts_match = total_amount_before == total_amount_after
    return {
        "source_sheet_name": source_sheet_name,
        "rows_before": rows_before,
        "rows_after": rows_after,
        "blank_rows_removed": blank_rows_removed,
        "merged_ranges_unmerged": merged_ranges_unmerged,
        "total_amount_before": float(total_amount_before),
        "total_amount_after": float(total_amount_after),
        "total_amount_before_str": str(total_amount_before),
        "total_amount_after_str": str(total_amount_after),
        "amounts_match": amounts_match,
        "unique_students_before": unique_students_before,
        "unique_students_after": unique_students_after,
        "fee_head_changed_count": fee_head_changed_count,
        "warnings": warnings,
        "output_columns": output_columns,
        "preview_rows": preview_rows,
    }
