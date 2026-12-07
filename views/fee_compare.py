    """Fee Compare page — compares MAIN (long) vs SORTED (wide) fee workbooks."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

from core.fee_compare_logic import MissingColumnsError, compare_workbooks

if "fc_result" not in st.session_state:
    st.session_state["fc_result"] = None

_COMPARE_LOGO_SVG = """
<svg width="26" height="26" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <path d="M6 10h16M18 6l4 4-4 4" stroke="#FFFFFF" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M22 18H6M10 14l-4 4 4 4" stroke="#93C5FD" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
""".strip()

_MODE_BADGE_SVG = """
<svg width="15" height="15" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" stroke="#22C55E" stroke-width="2" stroke-linecap="round"/>
  <polyline points="22 4 12 14.01 9 11.01" stroke="#22C55E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
""".strip()


def _render_fc_hero() -> None:
    st.markdown(
        f"""
        <div class="eb-hero">
          <div class="eb-hero-left">
            <div class="eb-logo-wrap">{_COMPARE_LOGO_SVG}</div>
            <div>
              <h1 class="eb-title">Fee Compare</h1>
              <p class="eb-subtitle">Reconcile MAIN (long) and SORTED (wide) fee workbooks 1-to-1 in memory.</p>
            </div>
          </div>
          <div class="eb-clients-wrap">
            <span class="eb-clients-label">Engine</span>
            <div class="eb-badges">
              <span class="eb-badge">
                <span class="eb-client-logo">{_MODE_BADGE_SVG}</span>
                <span>1-to-1 Match</span>
              </span>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_fc_steps(active_step: int) -> None:
    steps = [(1, "Upload Files"), (2, "Compare"), (3, "Download")]
    parts: list[str] = ['<div class="eb-steps">']
    for num, label in steps:
        if num < active_step:
            cls = "eb-step is-done"
            marker = "&#10003;"
        elif num == active_step:
            cls = "eb-step is-active"
            marker = str(num)
        else:
            cls = "eb-step"
            marker = str(num)
        parts.append(
            f'<div class="{cls}">'
            f'<span class="eb-step-num">{marker}</span>'
            f"<span>{label}</span>"
            "</div>"
        )
    parts.append("</div>")
    st.markdown("".join(parts), unsafe_allow_html=True)


def _render_fc_features() -> None:
    cards = [
        (
            "Enrollment-safe AdmissionNo fill",
            "Forward-fills and backward-fills missing AdmissionNo values strictly within each Enrollment group.",
            '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="8.5" cy="7" r="4"/><polyline points="17 11 19 13 23 9"/></svg>',
        ),
        (
            "Smart fee head &amp; mode aliases",
            "Normalizes Roman numerals, punctuation, and payment mode variants using editable alias dictionaries.",
            '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 7h16M4 12h10M4 17h7"/><circle cx="18" cy="15" r="3"/></svg>',
        ),
        (
            "1-to-1 match &amp; styled export",
            "Consumes each Sorted payment once and exports unmatched Main rows with original styles preserved.",
            '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>',
        ),
    ]
    html_cards = ['<div class="eb-feature-grid">']
    for title, desc, icon_svg in cards:
        html_cards.append(
            f'<div class="eb-feature-card">'
            f'<div class="eb-feature-icon">{icon_svg}</div>'
            f'<p class="eb-feature-title">{title}</p>'
            f'<p class="eb-feature-desc">{desc}</p>'
            "</div>"
        )
    html_cards.append("</div>")
    st.markdown("".join(html_cards), unsafe_allow_html=True)


def _render_fc_footer() -> None:
    st.markdown(
        '<div class="eb-footer">ExcelBOT · Fee Compare &middot; Files are processed in memory and never stored</div>',
        unsafe_allow_html=True,
    )


_render_fc_hero()
step_placeholder = st.empty()

col_main, col_sorted = st.columns(2)
with col_main:
    main_file = st.file_uploader(
        "Main file (.xlsx — long format)",
        type=["xlsx"],
        key="fc_main_uploader",
        help="Workbook with one row per fee head (Enrollment, AdmissionNo, ReceiptDate, FeeHeadName, ModeOfPayment, Amount...).",
    )

with col_sorted:
    sorted_file = st.file_uploader(
        "Sorted file (.xlsx — wide format)",
        type=["xlsx"],
        key="fc_sorted_uploader",
        help="Wide receipt workbook with fee head columns between RecStatus and Total.",
    )

compare_disabled = main_file is None or sorted_file is None
compare_clicked = st.button(
    "Compare",
    type="primary",
    icon=":material/compare_arrows:",
    disabled=compare_disabled,
    width="stretch",
)

if compare_clicked and main_file is not None and sorted_file is not None:
    main_bytes = main_file.getvalue()
    sorted_bytes = sorted_file.getvalue()
    main_stem = Path(main_file.name).stem
    output_filename = f"{main_stem}_unmatched.xlsx"

    with st.spinner("Comparing workbooks in memory..."):
        try:
            result = compare_workbooks(main_bytes, sorted_bytes)
            st.session_state["fc_result"] = {
                "signature": (
                    main_file.name,
                    len(main_bytes),
                    hash(main_bytes),
                    sorted_file.name,
                    len(sorted_bytes),
                    hash(sorted_bytes),
                ),
                "output_filename": output_filename,
                "result": result,
                "error": None,
            }
        except MissingColumnsError as exc:
            st.session_state["fc_result"] = {
                "signature": None,
                "error": str(exc),
            }
        except Exception as exc:
            st.session_state["fc_result"] = {
                "signature": None,
                "error": f"Unexpected error while comparing files: {exc}",
            }

state: dict[str, Any] | None = st.session_state.get("fc_result")
if state is None:
    with step_placeholder.container():
        _render_fc_steps(active_step=2 if not compare_disabled else 1)
    _render_fc_features()
    _render_fc_footer()
    st.stop()

if state.get("error"):
    with step_placeholder.container():
        _render_fc_steps(active_step=1)
    st.error(state["error"], icon=":material/error:")
    _render_fc_footer()
    st.stop()

if main_file is not None and sorted_file is not None:
    current_sig = (
        main_file.name,
        len(main_file.getvalue()),
        hash(main_file.getvalue()),
        sorted_file.name,
        len(sorted_file.getvalue()),
        hash(sorted_file.getvalue()),
    )
    if state.get("signature") != current_sig:
        with step_placeholder.container():
            _render_fc_steps(active_step=2)
        st.info("Files changed. Click **Compare** to run comparison on the current files.")
        _render_fc_features()
        _render_fc_footer()
        st.stop()
else:
    with step_placeholder.container():
        _render_fc_steps(active_step=1)
    _render_fc_features()
    _render_fc_footer()
    st.stop()

with step_placeholder.container():
    _render_fc_steps(active_step=3)

res = state["result"]
output_filename = state["output_filename"]

m1, m2, m3 = st.columns(3)
with m1:
    st.metric("Total main rows", f"{res.total_main_rows:,}")
with m2:
    st.metric("Matched rows removed", f"{res.matched_rows_removed:,}")
with m3:
    st.metric("Remaining rows", f"{res.remaining_rows:,}")

st.download_button(
    label=f"Download unmatched Excel ({output_filename})",
    data=res.output_bytes,
    file_name=output_filename,
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    type="primary",
    icon=":material/download:",
    width="stretch",
)

st.subheader("Preview of remaining rows")
if res.preview_rows:
    preview_df = pd.DataFrame(res.preview_rows)
    st.dataframe(preview_df, width="stretch", hide_index=True)
else:
    st.success("All main rows matched the sorted file — 0 remaining rows.")

with st.expander("Names not recognized", expanded=False):
    has_unrecognized = any(
        [
            res.unrecognized_fee_heads_main,
            res.unrecognized_fee_heads_sorted,
            res.unrecognized_modes_main,
            res.unrecognized_modes_sorted,
        ]
    )
    if not has_unrecognized:
        st.write("All fee head names and payment modes were recognized or matched across both files.")
    else:
        if res.unrecognized_fee_heads_main:
            st.markdown("**Fee heads only in Main:**")
            st.write(res.unrecognized_fee_heads_main)
        if res.unrecognized_fee_heads_sorted:
            st.markdown("**Fee heads only in Sorted:**")
            st.write(res.unrecognized_fee_heads_sorted)
        if res.unrecognized_modes_main:
            st.markdown("**Modes only in Main:**")
            st.write(res.unrecognized_modes_main)
        if res.unrecognized_modes_sorted:
            st.markdown("**Modes only in Sorted:**")
            st.write(res.unrecognized_modes_sorted)

_render_fc_footer()
