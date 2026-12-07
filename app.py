"""ExcelBOT — Multipage Streamlit entrypoint."""

from __future__ import annotations

import streamlit as st

from ui.styles import load_styles

st.set_page_config(
    page_title="ExcelBOT",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

upload_fees_page = st.Page(
    "views/upload_fees.py",
    title="Upload Fees",
    icon=":material/upload_file:",
    default=True,
)
fee_compare_page = st.Page(
    "views/fee_compare.py",
    title="Fee Compare",
    icon=":material/compare_arrows:",
)

pg = st.navigation([upload_fees_page, fee_compare_page], position="hidden")

with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
    with st.container(horizontal=True, vertical_alignment="center"):
        st.page_link(upload_fees_page, label="Upload Fees", icon=":material/upload_file:")
        st.page_link(fee_compare_page, label="Fee Compare", icon=":material/compare_arrows:")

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

pg.run()
