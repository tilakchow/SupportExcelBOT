"""Modular Streamlit UI components for ExcelBOT."""

from __future__ import annotations

import base64
import html
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

_SUN_LOGO_SVG = """
<svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <circle cx="12" cy="12" r="4.5" fill="#F59E0B"/>
  <path d="M12 2v2.5M12 19.5V22M4.93 4.93l1.77 1.77M17.3 17.3l1.77 1.77M2 12h2.5M19.5 12H22M4.93 19.07l1.77-1.77M17.3 6.7l1.77-1.77" stroke="#D97706" stroke-width="2" stroke-linecap="round"/>
</svg>
""".strip()

_DEFAULT_CLIENT_SVG = """
<svg width="15" height="15" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <path d="M12 3L2 8l10 5 10-5-10-5z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>
  <path d="M6 10.5V16c0 1.7 2.7 3 6 3s6-1.3 6-3v-5.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
</svg>
""".strip()


@dataclass(frozen=True)
class ClientBadge:
    """Represents a client school or college displayed in the ExcelBOT header."""

    name: str
    logo_svg: str = _DEFAULT_CLIENT_SVG
    logo_path: str | None = None


# Add new client schools/colleges here (optionally point logo_path to a local PNG/SVG under assets/).
SUPPORTED_CLIENTS: tuple[ClientBadge, ...] = (
    ClientBadge(name="Sun Institute", logo_svg=_SUN_LOGO_SVG),
)

_LOGO_SVG = """
<svg width="26" height="26" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <rect x="3" y="4" width="18" height="20" rx="3" stroke="#FFFFFF" stroke-width="2"/>
  <line x1="3" y1="10" x2="21" y2="10" stroke="#FFFFFF" stroke-width="2"/>
  <line x1="9.5" y1="10" x2="9.5" y2="24" stroke="#FFFFFF" stroke-width="1.75"/>
  <line x1="3" y1="16.5" x2="21" y2="16.5" stroke="#FFFFFF" stroke-width="1.5" stroke-opacity="0.75"/>
  <path d="M22.5 2L23.5 4.8L26.3 5.8L23.5 6.8L22.5 9.6L21.5 6.8L18.7 5.8L21.5 4.8L22.5 2Z" fill="#93C5FD"/>
</svg>
""".strip()


def _render_client_logo(client: ClientBadge) -> str:
    """Return an inline SVG or base64 data-URI <img> for a client badge (offline-safe)."""
    if client.logo_path:
        path = Path(client.logo_path)
        if path.is_file():
            ext = path.suffix.lower().lstrip(".")
            mime = "image/svg+xml" if ext == "svg" else f"image/{'jpeg' if ext == 'jpg' else ext}"
            b64 = base64.b64encode(path.read_bytes()).decode("ascii")
            return f'<img class="eb-client-logo-img" src="data:{mime};base64,{b64}" alt="" />'
    return f'<span class="eb-client-logo">{client.logo_svg}</span>'


def render_hero_header(clients: tuple[ClientBadge, ...] = SUPPORTED_CLIENTS) -> None:
    """Render the ExcelBOT hero banner with inline SVG logo and supported clients."""
    client_chips = "".join(
        f'<span class="eb-badge">{_render_client_logo(client)}<span>{html.escape(client.name)}</span></span>'
        for client in clients
    )
    st.markdown(
        f"""
        <div class="eb-hero">
          <div class="eb-hero-left">
            <div class="eb-logo-wrap">{_LOGO_SVG}</div>
            <div>
              <h1 class="eb-title">ExcelBOT</h1>
              <p class="eb-subtitle">Clean fee sheets in seconds. Nothing is stored or sent anywhere.</p>
            </div>
          </div>
          <div class="eb-clients-wrap">
            <span class="eb-clients-label">Clients</span>
            <div class="eb-badges">{client_chips}</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_step_indicator(active_step: int) -> None:
    """Render the 3-step workflow indicator (1 Upload -> 2 Review -> 3 Download)."""
    steps = [
        (1, "Upload"),
        (2, "Review"),
        (3, "Download"),
    ]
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
            f"<span>{html.escape(label)}</span>"
            "</div>"
        )
    parts.append("</div>")
    st.markdown("".join(parts), unsafe_allow_html=True)


def render_empty_state_features() -> None:
    """Render the three 'What ExcelBOT does' cards under the uploader before upload."""
    cards = [
        (
            "Fill admission numbers &amp; unmerge",
            "Propagates AdmissionNo safely within each student block and unmerges receipt cells without crossing gaps.",
            '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/></svg>',
        ),
        (
            "Clean fee heads &amp; dates",
            "Trims FeeHeadName prefixes cleanly and converts text dates into true Excel dates formatted as dd-mmm-yy.",
            '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>',
        ),
        (
            "Remove gaps &amp; verify totals",
            "Deletes empty separator rows, preserves every Amount value, and reconciles totals before and after.",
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


def _extract_sheet_chips(error_message: str) -> list[str]:
    """Parse quoted sheet names from a SheetNotFoundError message."""
    marker = "Available sheets:"
    if marker not in error_message:
        return []
    tail = error_message.split(marker, 1)[1].strip()
    if tail == "(none)":
        return []
    return re.findall(r"['\"]([^'\"]+)['\"]", tail)


def render_error_card(title: str, error_message: str, hint: str | None = None) -> None:
    """Render a styled error card with actionable guidance and sheet chips if available."""
    chips = _extract_sheet_chips(error_message)
    clean_msg = error_message.split("Available sheets:", 1)[0].strip()
    chips_html = ""
    if chips:
        chip_spans = "".join(f'<span class="eb-chip">{html.escape(s)}</span>' for s in chips)
        chips_html = (
            '<div class="eb-error-hint">Available sheets in your workbook:</div>'
            f'<div class="eb-chips">{chip_spans}</div>'
        )
    hint_html = f'<p class="eb-error-hint">{html.escape(hint)}</p>' if hint else ""

    st.markdown(
        f"""
        <div class="eb-error-card">
          <p class="eb-error-title">&#9888; {html.escape(title)}</p>
          <p class="eb-error-body">{html.escape(clean_msg)}</p>
          {chips_html}
          {hint_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_result_banner(report: dict[str, Any]) -> None:
    """Render the big success or mismatch banner for the cleaned workbook."""
    sheet_name = html.escape(str(report["source_sheet_name"]))
    before_amt = f"{report['total_amount_before']:,.2f}"
    after_amt = f"{report['total_amount_after']:,.2f}"

    if report["amounts_match"]:
        st.markdown(
            f"""
            <div class="eb-banner eb-banner-success">
              <div class="eb-banner-icon">&#9989;</div>
              <div>
                <p class="eb-banner-title">Cleaned successfully, totals match</p>
                <p class="eb-banner-sub">
                  Processed sheet <strong>{sheet_name}</strong> in memory.
                  Total Amount verified at <strong>{after_amt}</strong> across {report['rows_after']:,} rows.
                </p>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="eb-banner eb-banner-error">
              <div class="eb-banner-icon">&#10060;</div>
              <div>
                <p class="eb-banner-title">Totals do not match, do not upload</p>
                <p class="eb-banner-sub">
                  Before: <strong>{before_amt}</strong> vs After: <strong>{after_amt}</strong>.
                  Review the Warnings and Details tabs before importing into your ERP.
                </p>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_kpi_cards(report: dict[str, Any]) -> None:
    """Render the 6 KPI summary cards."""
    amt_match = report["amounts_match"]
    amt_sub_cls = "eb-kpi-sub is-ok" if amt_match else "eb-kpi-sub is-bad"
    amt_sub_text = (
        f"&#10003; Before: {report['total_amount_before']:,.0f}"
        if amt_match
        else f"&#10007; Before: {report['total_amount_before']:,.0f}"
    )

    kpis = [
        (
            "Rows",
            f"{report['rows_before']:,} &rarr; {report['rows_after']:,}",
            "Header excluded",
            "eb-kpi-sub",
        ),
        (
            "Students",
            f"{report['unique_students_after']:,}",
            f"Before: {report['unique_students_before']:,}",
            "eb-kpi-sub",
        ),
        (
            "Blank rows removed",
            f"{report['blank_rows_removed']:,}",
            "Separator gaps cleared",
            "eb-kpi-sub",
        ),
        (
            "Merged ranges",
            f"{report['merged_ranges_unmerged']:,}",
            "Unmerged cleanly",
            "eb-kpi-sub",
        ),
        (
            "FeeHeadName edited",
            f"{report['fee_head_changed_count']:,}",
            "Prefixes trimmed",
            "eb-kpi-sub",
        ),
        (
            "Total Amount",
            f"{report['total_amount_after']:,.0f}",
            amt_sub_text,
            amt_sub_cls,
        ),
    ]

    parts = ['<div class="eb-kpi-grid">']
    for label, value, sub, sub_cls in kpis:
        parts.append(
            '<div class="eb-kpi">'
            f'<div class="eb-kpi-label">{label}</div>'
            f'<div class="eb-kpi-value">{value}</div>'
            f'<div class="{sub_cls}">{sub}</div>'
            "</div>"
        )
    parts.append("</div>")
    st.markdown("".join(parts), unsafe_allow_html=True)


def render_preview_tab(report: dict[str, Any]) -> None:
    """Render the styled 20-row preview dataframe."""
    preview_rows = report["preview_rows"]
    if not preview_rows:
        st.caption("No data rows present after cleaning (header-only sheet).")
        return

    df = pd.DataFrame(preview_rows)
    col_config: dict[str, Any] = {}
    if "AdmissionNo" in df.columns:
        df["AdmissionNo"] = df["AdmissionNo"].astype(object)
        col_config["AdmissionNo"] = st.column_config.TextColumn("AdmissionNo")
    if "ReceiptDate" in df.columns:
        col_config["ReceiptDate"] = st.column_config.TextColumn("ReceiptDate")
    if "Amount" in df.columns:
        df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
        col_config["Amount"] = st.column_config.NumberColumn(
            "Amount", format="localized", alignment="right"
        )

    st.caption(f"Showing first {len(df)} of {report['rows_after']:,} cleaned rows.")
    st.dataframe(df, hide_index=True, column_config=col_config)


def render_warnings_tab(warnings: list[str]) -> None:
    """Render grouped warnings with amber styling or a calm empty state."""
    count = len(warnings)
    if count == 0:
        st.markdown(
            '<div class="eb-clean-pill">&#10003; No warnings detected. Every row and date parsed cleanly.</div>',
            unsafe_allow_html=True,
        )
        return

    st.markdown(
        f'<div class="eb-warning-header">'
        f'<strong>Validation warnings</strong>'
        f'<span class="eb-count-pill">{count}</span>'
        f"</div>",
        unsafe_allow_html=True,
    )
    items_html = "".join(
        f'<div class="eb-warning-item">&#9888; {html.escape(w)}</div>' for w in warnings
    )
    st.markdown(items_html, unsafe_allow_html=True)


def render_details_tab(report: dict[str, Any]) -> None:
    """Render full structured report metrics and expandable raw report JSON."""
    summary = {
        "source_sheet_name": report["source_sheet_name"],
        "rows_before": report["rows_before"],
        "rows_after": report["rows_after"],
        "blank_rows_removed": report["blank_rows_removed"],
        "merged_ranges_unmerged": report["merged_ranges_unmerged"],
        "unique_students_before": report["unique_students_before"],
        "unique_students_after": report["unique_students_after"],
        "fee_head_changed_count": report["fee_head_changed_count"],
        "total_amount_before": report["total_amount_before_str"],
        "total_amount_after": report["total_amount_after_str"],
        "amounts_match": report["amounts_match"],
        "warning_count": len(report["warnings"]),
        "output_columns": report["output_columns"],
    }
    st.json(summary, expanded=True)
    with st.expander("Full report payload"):
        st.json(report)


def render_footer() -> None:
    """Render the muted ExcelBOT footer."""
    st.markdown(
        '<div class="eb-footer">ExcelBOT v1.0 &middot; Files are processed in memory and never stored</div>',
        unsafe_allow_html=True,
    )
