"""Offline CSS theme tokens and component styling for ExcelBOT."""

from __future__ import annotations

import streamlit as st

_DARK_THEME_CSS = """
:root {
    --eb-bg: #0B1120;
    --eb-surface: #111827;
    --eb-card: #162032;
    --eb-text: #F1F5F9;
    --eb-muted: #94A3B8;
    --eb-border: #243247;
    --eb-primary: #3B82F6;
    --eb-primary-text: #93C5FD;
    --eb-primary-soft: rgba(59, 130, 246, 0.16);
    --eb-success: #22C55E;
    --eb-success-text: #4ADE80;
    --eb-success-bg: rgba(34, 197, 94, 0.13);
    --eb-success-border: rgba(74, 222, 128, 0.35);
    --eb-warning: #F59E0B;
    --eb-warning-text: #FCD34D;
    --eb-warning-bg: rgba(245, 158, 11, 0.13);
    --eb-warning-border: rgba(251, 191, 36, 0.35);
    --eb-danger: #EF4444;
    --eb-danger-text: #FCA5A5;
    --eb-danger-bg: rgba(239, 68, 68, 0.14);
    --eb-danger-border: rgba(248, 113, 113, 0.38);
    --eb-shadow: 0 2px 6px rgba(0, 0, 0, 0.35), 0 10px 24px rgba(0, 0, 0, 0.25);
    --eb-radius: 12px;
}
"""

_LIGHT_THEME_CSS = """
:root {
    --eb-bg: #FFFFFF;
    --eb-surface: #F8FAFC;
    --eb-card: #FFFFFF;
    --eb-text: #0F172A;
    --eb-muted: #475569;
    --eb-border: #E2E8F0;
    --eb-primary: #2563EB;
    --eb-primary-text: #1D4ED8;
    --eb-primary-soft: rgba(37, 99, 235, 0.10);
    --eb-success: #16A34A;
    --eb-success-text: #15803D;
    --eb-success-bg: rgba(22, 163, 74, 0.10);
    --eb-success-border: rgba(22, 163, 74, 0.32);
    --eb-warning: #D97706;
    --eb-warning-text: #B45309;
    --eb-warning-bg: rgba(217, 119, 6, 0.10);
    --eb-warning-border: rgba(217, 119, 6, 0.32);
    --eb-danger: #DC2626;
    --eb-danger-text: #B91C1C;
    --eb-danger-bg: rgba(220, 38, 38, 0.09);
    --eb-danger-border: rgba(220, 38, 38, 0.32);
    --eb-shadow: 0 1px 3px rgba(15, 23, 42, 0.06), 0 6px 18px rgba(15, 23, 42, 0.04);
    --eb-radius: 12px;
}

/* Override Streamlit's dark base variables cleanly when user switches to Light mode */
html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background-color: #FFFFFF !important;
    color: #0F172A !important;
    color-scheme: light !important;
}

.stApp p, .stApp label, .stApp small,
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary span,
[data-testid="stTabs"] button[role="tab"],
[data-testid="stTabs"] button[role="tab"] p {
    color: #0F172A !important;
}

[data-testid="stBaseButton-primary"],
[data-testid="stBaseButton-primary"] *,
[data-testid="stDownloadButton"] button,
[data-testid="stDownloadButton"] button * {
    color: #FFFFFF !important;
}

[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] *,
[data-testid="stFileUploader"] small {
    color: #475569 !important;
}

[data-testid="stFileUploader"],
[data-testid="stStatusWidget"] {
    background-color: #F8FAFC !important;
    border-color: #CBD5E1 !important;
    color: #0F172A !important;
}

[data-testid="stExpander"],
[data-testid="stExpander"] details {
    background-color: #F8FAFC !important;
    border-color: #E2E8F0 !important;
    border-radius: 12px !important;
    color: #0F172A !important;
}

[data-testid="stFileUploaderDropzone"] button,
[data-testid="stBaseButton-secondary"] {
    background-color: #FFFFFF !important;
    color: #0F172A !important;
    border-color: #CBD5E1 !important;
}

[data-testid="stBaseButton-secondary"] * {
    color: #0F172A !important;
}

[data-testid="stButtonGroup"] [role="radiogroup"] {
    background-color: #F1F5F9 !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 10px !important;
}

[data-testid="stButtonGroup"] button[data-variant="segmented_control"] {
    background-color: #F1F5F9 !important;
    color: #334155 !important;
    border-color: #CBD5E1 !important;
}

[data-testid="stButtonGroup"] button[data-variant="segmented_control"] * {
    color: #334155 !important;
}

[data-testid="stButtonGroup"] button[data-variant="segmented_control"][aria-checked="true"],
[data-testid="stButtonGroup"] button[data-variant="segmented_control"][data-selected="true"] {
    background-color: #2563EB !important;
    color: #FFFFFF !important;
    border-color: #2563EB !important;
}

[data-testid="stButtonGroup"] button[data-variant="segmented_control"][aria-checked="true"] *,
[data-testid="stButtonGroup"] button[data-variant="segmented_control"][data-selected="true"] * {
    color: #FFFFFF !important;
}

[data-testid="stTextInput"] input {
    background-color: #FFFFFF !important;
    color: #0F172A !important;
    border-color: #CBD5E1 !important;
}

[data-testid="stFileUploaderFile"],
[data-testid="stFileUploaderFile"] > div {
    background-color: #FFFFFF !important;
    color: #0F172A !important;
    border-radius: 8px !important;
}

[data-testid="stFileUploaderFileName"] {
    color: #0F172A !important;
}

[data-testid="stTabs"] button[role="tab"][aria-selected="true"],
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] p {
    color: #2563EB !important;
}

[data-testid="stDataFrame"] {
    filter: invert(0.92) hue-rotate(180deg);
    border: 1px solid #CBD5E1;
    border-radius: 10px;
    overflow: hidden;
}

[data-testid="stJson"] {
    background-color: #F8FAFC !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 10px !important;
    padding: 0.75rem !important;
    filter: invert(0.93) hue-rotate(180deg);
}
"""

_COMMON_CSS = """
/* Hide default Streamlit chrome (header bar, menu, deploy button, footer) */
#MainMenu,
footer,
header[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stAppDeployButton"],
[data-testid="stDecoration"] {
    display: none !important;
    visibility: hidden !important;
}

.stApp {
    font-family: Inter, "Segoe UI", system-ui, -apple-system, BlinkMacSystemFont, sans-serif;
    background-color: var(--eb-bg);
    color: var(--eb-text);
}

[data-testid="stMainBlockContainer"],
.stMainBlockContainer,
.block-container {
    max-width: 1120px;
    padding-top: 1.5rem !important;
    padding-bottom: 2.5rem !important;
}

/* Top navigation links */
[data-testid="stPageLink-NavLink"] {
    border: 1px solid var(--eb-border);
    background-color: var(--eb-surface);
    border-radius: 10px;
    padding: 0.35rem 0.85rem !important;
    transition: border-color 0.15s ease, background-color 0.15s ease;
}

[data-testid="stPageLink-NavLink"]:hover {
    border-color: var(--eb-primary);
    background-color: var(--eb-primary-soft);
}

[data-testid="stPageLink-NavLink"][aria-current="page"] {
    border-color: var(--eb-primary);
    background-color: var(--eb-primary-soft);
}

/* Compact top bar for theme toggle */
.eb-topbar-label {
    font-size: 0.78rem;
    color: var(--eb-muted);
    font-weight: 500;
}

/* Hero header */
.eb-hero {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    padding: 1.25rem 1.5rem;
    border-radius: var(--eb-radius);
    background: var(--eb-surface);
    border: 1px solid var(--eb-border);
    box-shadow: var(--eb-shadow);
    margin-bottom: 1rem;
}

.eb-hero-left {
    display: flex;
    align-items: center;
    gap: 0.95rem;
}

.eb-logo-wrap {
    width: 46px;
    height: 46px;
    border-radius: 12px;
    background: linear-gradient(135deg, #1E40AF 0%, #3B82F6 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    box-shadow: 0 4px 14px rgba(59, 130, 246, 0.35);
}

.eb-title {
    margin: 0;
    font-size: 1.6rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    line-height: 1.2;
    color: var(--eb-text);
}

.eb-subtitle {
    margin: 0.2rem 0 0 0;
    font-size: 0.92rem;
    color: var(--eb-muted);
    line-height: 1.4;
}

.eb-clients-wrap {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 0.35rem;
}

.eb-clients-label {
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--eb-muted);
}

.eb-badges {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    align-items: center;
    justify-content: flex-end;
}

.eb-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.32rem 0.74rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--eb-primary-text);
    background: var(--eb-primary-soft);
    border: 1px solid rgba(59, 130, 246, 0.28);
    white-space: nowrap;
}

.eb-client-logo {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    line-height: 1;
    flex-shrink: 0;
}

.eb-client-logo-img {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    object-fit: contain;
    flex-shrink: 0;
}

/* Step indicator */
.eb-steps {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.65rem;
    margin-bottom: 1.15rem;
}

.eb-step {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    padding: 0.65rem 0.9rem;
    border-radius: var(--eb-radius);
    background: var(--eb-surface);
    border: 1px solid var(--eb-border);
    color: var(--eb-muted);
    font-size: 0.88rem;
    font-weight: 500;
}

.eb-step.is-active {
    background: var(--eb-primary-soft);
    border-color: rgba(59, 130, 246, 0.45);
    color: var(--eb-text);
    font-weight: 600;
}

.eb-step.is-done {
    background: var(--eb-success-bg);
    border-color: var(--eb-success-border);
    color: var(--eb-text);
    font-weight: 600;
}

.eb-step-num {
    width: 24px;
    height: 24px;
    border-radius: 999px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.78rem;
    font-weight: 700;
    flex-shrink: 0;
    background: rgba(148, 163, 184, 0.18);
    color: var(--eb-text);
}

.eb-step.is-active .eb-step-num {
    background: var(--eb-primary);
    color: #FFFFFF;
}

.eb-step.is-done .eb-step-num {
    background: var(--eb-success);
    color: #FFFFFF;
}

/* Styled upload dropzone enhancement */
[data-testid="stFileUploader"] {
    background: var(--eb-surface);
    border: 1.5px dashed rgba(59, 130, 246, 0.45);
    border-radius: var(--eb-radius);
    padding: 1rem 1.15rem;
    box-shadow: var(--eb-shadow);
}

[data-testid="stFileUploaderDropzone"] {
    border: none !important;
    background: transparent !important;
}

/* Empty-state feature cards */
.eb-feature-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.9rem;
    margin-top: 1rem;
}

.eb-feature-card {
    padding: 1.1rem 1.15rem;
    border-radius: var(--eb-radius);
    background: var(--eb-surface);
    border: 1px solid var(--eb-border);
    box-shadow: var(--eb-shadow);
}

.eb-feature-icon {
    width: 34px;
    height: 34px;
    border-radius: 9px;
    background: var(--eb-primary-soft);
    color: var(--eb-primary-text);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 0.7rem;
}

.eb-feature-title {
    margin: 0 0 0.3rem 0;
    font-size: 0.95rem;
    font-weight: 600;
    color: var(--eb-text);
}

.eb-feature-desc {
    margin: 0;
    font-size: 0.84rem;
    line-height: 1.45;
    color: var(--eb-muted);
}

/* Status banners */
.eb-banner {
    display: flex;
    align-items: flex-start;
    gap: 0.85rem;
    padding: 1rem 1.2rem;
    border-radius: var(--eb-radius);
    margin: 0.85rem 0 0.9rem 0;
    box-shadow: var(--eb-shadow);
}

.eb-banner-success {
    background: var(--eb-success-bg);
    border: 1px solid var(--eb-success-border);
}

.eb-banner-error {
    background: var(--eb-danger-bg);
    border: 1px solid var(--eb-danger-border);
}

.eb-banner-icon {
    font-size: 1.35rem;
    line-height: 1.2;
    flex-shrink: 0;
}

.eb-banner-title {
    margin: 0;
    font-size: 1.02rem;
    font-weight: 700;
    color: var(--eb-text);
}

.eb-banner-sub {
    margin: 0.2rem 0 0 0;
    font-size: 0.88rem;
    color: var(--eb-muted);
}

/* Error card & sheet chips */
.eb-error-card {
    padding: 1.15rem 1.25rem;
    border-radius: var(--eb-radius);
    background: var(--eb-danger-bg);
    border: 1px solid var(--eb-danger-border);
    box-shadow: var(--eb-shadow);
    margin-top: 0.85rem;
}

.eb-error-title {
    margin: 0;
    font-size: 1.02rem;
    font-weight: 700;
    color: var(--eb-danger-text);
}

.eb-error-body {
    margin: 0.35rem 0 0 0;
    font-size: 0.9rem;
    color: var(--eb-text);
    line-height: 1.45;
}

.eb-error-hint {
    margin: 0.6rem 0 0 0;
    font-size: 0.84rem;
    color: var(--eb-muted);
}

.eb-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
    margin-top: 0.55rem;
}

.eb-chip {
    display: inline-block;
    padding: 0.25rem 0.65rem;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 600;
    background: var(--eb-card);
    border: 1px solid var(--eb-border);
    color: var(--eb-text);
}

/* KPI grid */
.eb-kpi-grid {
    display: grid;
    grid-template-columns: repeat(6, minmax(0, 1fr));
    gap: 0.75rem;
    margin: 0.9rem 0 1.1rem 0;
}

.eb-kpi {
    padding: 0.9rem 0.95rem;
    border-radius: var(--eb-radius);
    background: var(--eb-surface);
    border: 1px solid var(--eb-border);
    box-shadow: var(--eb-shadow);
}

.eb-kpi-label {
    font-size: 0.76rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    color: var(--eb-muted);
    margin-bottom: 0.35rem;
}

.eb-kpi-value {
    font-size: 1.25rem;
    font-weight: 700;
    color: var(--eb-text);
    line-height: 1.2;
}

.eb-kpi-sub {
    font-size: 0.78rem;
    color: var(--eb-muted);
    margin-top: 0.28rem;
}

.eb-kpi-sub.is-ok {
    color: var(--eb-success-text);
    font-weight: 600;
}

.eb-kpi-sub.is-bad {
    color: var(--eb-danger-text);
    font-weight: 600;
}

/* Warning list items */
.eb-warning-header {
    display: flex;
    align-items: center;
    gap: 0.55rem;
    margin-bottom: 0.65rem;
}

.eb-count-pill {
    padding: 0.18rem 0.55rem;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 700;
    background: var(--eb-warning-bg);
    color: var(--eb-warning-text);
    border: 1px solid var(--eb-warning-border);
}

.eb-warning-item {
    padding: 0.65rem 0.9rem;
    border-radius: 10px;
    background: var(--eb-warning-bg);
    border: 1px solid var(--eb-warning-border);
    color: var(--eb-text);
    font-size: 0.87rem;
    margin-bottom: 0.45rem;
}

.eb-clean-pill {
    padding: 0.85rem 1rem;
    border-radius: var(--eb-radius);
    background: var(--eb-success-bg);
    border: 1px solid var(--eb-success-border);
    color: var(--eb-text);
    font-size: 0.9rem;
    font-weight: 500;
}

/* Download button polish */
[data-testid="stDownloadButton"] button {
    border-radius: var(--eb-radius) !important;
    font-weight: 600 !important;
    padding: 0.7rem 1.2rem !important;
}

/* Footer */
.eb-footer {
    margin-top: 2.25rem;
    padding-top: 0.9rem;
    border-top: 1px solid var(--eb-border);
    text-align: center;
    font-size: 0.8rem;
    color: var(--eb-muted);
}

@media (max-width: 960px) {
    .eb-kpi-grid {
        grid-template-columns: repeat(3, minmax(0, 1fr));
    }
}

@media (max-width: 680px) {
    .eb-clients-wrap {
        align-items: flex-start;
    }
    .eb-badges {
        justify-content: flex-start;
    }
    .eb-steps,
    .eb-feature-grid {
        grid-template-columns: 1fr;
    }
    .eb-kpi-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}
"""


def load_styles(theme: str = "dark") -> None:
    """Inject offline CSS rules into the Streamlit page once per run."""
    palette_css = _LIGHT_THEME_CSS if theme.lower() == "light" else _DARK_THEME_CSS
    st.markdown(f"<style>\n{palette_css}\n{_COMMON_CSS}\n</style>", unsafe_allow_html=True)
