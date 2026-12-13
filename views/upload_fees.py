"""Upload Fees page — ExcelBOT fee-upload Excel cleaner."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import streamlit as st

from core.cleaner import InvalidSheetError, MultipleFeeSheets, SheetNotFoundError, clean_workbook
from ui.components import (
    render_details_tab,
    render_empty_state_features,
    render_error_card,
    render_footer,
    render_hero_header,
    render_kpi_cards,
    render_preview_tab,
    render_result_banner,
    render_step_indicator,
    render_warnings_tab,
)

if "uploader_key" not in st.session_state:
    st.session_state["uploader_key"] = 0
if "downloaded" not in st.session_state:
    st.session_state["downloaded"] = False
if "last_result" not in st.session_state:
    st.session_state["last_result"] = None


def _reset_session() -> None:
    st.session_state["uploader_key"] += 1
    st.session_state["downloaded"] = False
    st.session_state["last_result"] = None


def _mark_downloaded() -> None:
    st.session_state["downloaded"] = True


render_hero_header()
step_placeholder = st.empty()

uploaded_file = st.file_uploader(
    "Upload raw fee workbook (.xlsx)",
    type=["xlsx"],
    key=f"fee_uploader_{st.session_state['uploader_key']}",
    help="Any sheet name works. Put the fee column headers in row 1.",
)

with st.expander("Advanced options", expanded=False):
    fill_bank_details = st.toggle(
        "Fill bank details for online transfers",
        value=False,
        help="When enabled, populates AccountNumber and Bank on non-cash online/card transfer rows.",
    )
    if fill_bank_details:
        col_acct, col_bank = st.columns(2)
        with col_acct:
            account_number_input = st.text_input("Account number", value="6001037593")
        with col_bank:
            bank_name_input = st.text_input("Bank name", value="ICICI Bank")
    else:
        account_number_input = "6001037593"
        bank_name_input = "ICICI Bank"

if uploaded_file is None:
    st.session_state["downloaded"] = False
    st.session_state["last_result"] = None
    with step_placeholder.container():
        render_step_indicator(active_step=1)
    render_empty_state_features()
    render_footer()
    st.stop()

raw_bytes = uploaded_file.getvalue()
file_id = uploaded_file.file_id
sheet_name = None
if st.session_state.get("fee_choices_id") == file_id:
    sheet_name = st.selectbox("Choose a fee sheet", st.session_state.fee_choices,
                              index=None, key=f"sheet_{file_id}")
    if sheet_name is None:
        st.stop()
original_stem = Path(uploaded_file.name).stem
output_filename = f"{original_stem}_cleaned.xlsx"

raw_acct = account_number_input.strip()
parsed_account_number: int | str | None = (
    int(raw_acct) if raw_acct.isdigit() else (raw_acct or None)
)
parsed_bank_name = bank_name_input.strip() or None

cache_signature = (
    sheet_name,
    uploaded_file.name,
    len(raw_bytes),
    hash(raw_bytes),
    fill_bank_details,
    parsed_account_number,
    parsed_bank_name,
)

cached: dict[str, Any] | None = st.session_state["last_result"]
if cached is None or cached.get("signature") != cache_signature:
    st.session_state["downloaded"] = False
    with st.status("Processing workbook in memory...", expanded=True) as status:
        try:
            st.write("Reading file and checking worksheet...")
            st.write("Unmerging cells, filling student blocks, and cleaning FeeHeadName...")
            cleaned_bytes, report = clean_workbook(
                raw_bytes,
                sheet_name=sheet_name,
                fill_bank_details=fill_bank_details,
                account_number=parsed_account_number,
                bank_name=parsed_bank_name,
            )
            st.write("Validating totals and preparing cleaned workbook...")
            status.update(label="Cleaning complete", state="complete", expanded=False)
            st.session_state["last_result"] = {
                "signature": cache_signature,
                "cleaned_bytes": cleaned_bytes,
                "report": report,
                "error": None,
            }
        except MultipleFeeSheets as exc:
            st.session_state.fee_choices_id = file_id
            st.session_state.fee_choices = exc.names
            st.rerun()
        except (SheetNotFoundError, InvalidSheetError) as exc:
            status.update(label="Workbook check failed", state="error", expanded=False)
            st.session_state["last_result"] = {
                "signature": cache_signature,
                "error": ("Workbook check failed", str(exc)),
            }
        except Exception as exc:
            status.update(label="Unexpected processing error", state="error", expanded=False)
            st.session_state["last_result"] = {
                "signature": cache_signature,
                "error": ("Unexpected processing error", str(exc)),
            }

result_state: dict[str, Any] | None = st.session_state["last_result"]
if result_state is None:
    st.stop()
if result_state.get("error"):
    with step_placeholder.container():
        render_step_indicator(active_step=1)
    err_title, err_msg = result_state["error"]
    render_error_card(
        title=err_title,
        error_message=err_msg,
        hint="Check the fee column headers in row 1. The sheet can have any name.",
    )
    with st.container(horizontal=True, horizontal_alignment="right"):
        st.button("Clean another file", icon=":material/refresh:", on_click=_reset_session)
    render_footer()
    st.stop()

cleaned_bytes = result_state["cleaned_bytes"]
report = result_state["report"]

active_step = 3 if st.session_state["downloaded"] else 2
with step_placeholder.container():
    render_step_indicator(active_step=active_step)

render_result_banner(report)

st.download_button(
    label=f"Download cleaned Excel ({output_filename})",
    data=cleaned_bytes,
    file_name=output_filename,
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    type="primary",
    icon=":material/download:",
    width="stretch",
    on_click=_mark_downloaded,
)

with st.container(horizontal=True, horizontal_alignment="right"):
    st.button("Clean another file", icon=":material/refresh:", on_click=_reset_session)

render_kpi_cards(report)

tab_preview, tab_warnings, tab_details = st.tabs(
    [
        f"Preview ({len(report['preview_rows'])})",
        f"Warnings ({len(report['warnings'])})",
        "Details",
    ]
)

with tab_preview:
    render_preview_tab(report)

with tab_warnings:
    render_warnings_tab(report["warnings"])

with tab_details:
    render_details_tab(report)

render_footer()
