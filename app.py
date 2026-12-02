"""ExcelBOT — Deterministic fee-upload Excel cleaner (Streamlit UI)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import streamlit as st

from core.cleaner import InvalidSheetError, SheetNotFoundError, clean_workbook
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
from ui.styles import load_styles

st.set_page_config(
    page_title="ExcelBOT",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

if "uploader_key" not in st.session_state:
    st.session_state["uploader_key"] = 0
if "downloaded" not in st.session_state:
    st.session_state["downloaded"] = False
if "last_result" not in st.session_state:
    st.session_state["last_result"] = None

with st.container(horizontal=True, horizontal_alignment="right", vertical_alignment="center"):
    selected_theme = st.segmented_control(
        "Appearance",
        options=["Dark", "Light"],
        default="Dark",
        required=True,
        format_func=lambda opt: (
            ":material/dark_mode: Dark" if opt == "Dark" else ":material/light_mode: Light"
        ),
        key="theme_mode",
        label_visibility="collapsed",
    )

active_theme = selected_theme or "Dark"
load_styles(theme=active_theme)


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
    help="Drag and drop or browse for an .xlsx workbook containing 'UPLOAD FEES' or 'FEES UPLOAD'.",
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
original_stem = Path(uploaded_file.name).stem
output_filename = f"{original_stem}_cleaned.xlsx"

raw_acct = account_number_input.strip()
parsed_account_number: int | str | None = (
    int(raw_acct) if raw_acct.isdigit() else (raw_acct or None)
)
parsed_bank_name = bank_name_input.strip() or None

cache_signature = (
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
        hint="Ensure your workbook contains a sheet named 'UPLOAD FEES' or 'FEES UPLOAD' with a valid header row, then try again.",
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
