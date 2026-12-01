"""Offline CSS theme tokens and component styling for ExcelBOT."""

from __future__ import annotations

import streamlit as st

CUSTOM_CSS = """
<style>
:root {
    --eb-primary: #2563EB;
    --eb-primary-dark: #1E40AF;
    --eb-primary-soft: rgba(37, 99, 235, 0.10);
    --eb-success: #16A34A;
    --eb-success-bg: rgba(22, 163, 74, 0.10);
    --eb-success-border: rgba(22, 163, 74, 0.32);
    --eb-warning: #D97706;
    --eb-warning-bg: rgba(217, 119, 6, 0.10);
    --eb-warning-border: rgba(217, 119, 6, 0.32);
    --eb-danger: #DC2626;
    --eb-danger-bg: rgba(220, 38, 38, 0.10);
    --eb-danger-border: rgba(220, 38, 38, 0.32);
    --eb-surface: var(--secondary-background-color, #F8FAFC);
    --eb-card: var(--background-color, #FFFFFF);
    --eb-text: var(--text-color, #0F172A);
    --eb-muted: color-mix(in srgb, var(--text-color, #0F172A) 62%, transparent);
    --eb-border: color-mix(in srgb, var(--text-color, #0F172A) 13%, transparent);
    --eb-shadow: 0 1px 3px rgba(15, 23, 42, 0.06), 0 6px 18px rgba(15, 23, 42, 0.04);
    --eb-radius: 12px;
}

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
}

[data-testid="stMainBlockContainer"],
.stMainBlockContainer,
.block-container {
    max-width: 1120px;
    padding-top: 2rem !important;
    padding-bottom: 2.5rem !important;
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
    background: linear-gradient(135deg, #1E40AF 0%, #2563EB 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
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
    gap: 0.38rem;
    padding: 0.3rem 0.72rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    color: color-mix(in srgb, var(--eb-primary) 72%, var(--eb-text));
    background: var(--eb-primary-soft);
    border: 1px solid color-mix(in srgb, var(--eb-primary) 24%, transparent);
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
    border-color: color-mix(in srgb, var(--eb-primary) 45%, transparent);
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
    background: color-mix(in srgb, var(--text-color, #0F172A) 10%, transparent);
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
    border: 1.5px dashed color-mix(in srgb, var(--eb-primary) 40%, var(--eb-border));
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
    color: var(--eb-primary);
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
    color: var(--eb-danger);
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
    color: var(--eb-success);
    font-weight: 600;
}

.eb-kpi-sub.is-bad {
    color: var(--eb-danger);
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
    color: var(--eb-warning);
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
</style>
"""


def load_styles() -> None:
    """Inject offline CSS rules into the Streamlit page once per run."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
