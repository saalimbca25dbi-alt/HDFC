"""HDFC Retail Banking Analytics - Single-Screen Products & Cross-Sell Dashboard."""

import base64
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="HDFC Bank | Products Analytics",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------- PATHS & CONSTANTS ----------------
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = Path(__file__).resolve().parent / "assets"
LOAN_PRODUCTS = ("Home Loan", "Personal Loan", "Auto Loan")

PRODUCT_CATEGORY_MAP = {
    "Savings Account": "Core Banking",
    "Fixed Deposit": "Core Banking",
    "Mutual Fund": "Wealth & Invest",
    "Demat Account": "Wealth & Invest",
    "Credit Card": "Cards & Protection",
    "Insurance": "Cards & Protection",
    "Home Loan": "Loan Cross-Tag",
    "Personal Loan": "Loan Cross-Tag",
    "Auto Loan": "Loan Cross-Tag",
}

HDFC_BLUE = "#004C8F"
HDFC_NAVY = "#0B2545"
HDFC_RED = "#ED232A"
HDFC_GREEN = "#0E9F6E"
HDFC_GOLD = "#D97706"

INLINE_HDFC_LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 280 64" width="280" height="64">
  <rect x="4" y="4" width="56" height="56" rx="5" fill="#ED232A"/>
  <rect x="28" y="4" width="8" height="56" fill="#FFFFFF"/>
  <rect x="4" y="28" width="56" height="8" fill="#FFFFFF"/>
  <rect x="16" y="16" width="32" height="32" fill="#FFFFFF"/>
  <rect x="21" y="21" width="22" height="22" fill="#004C8F"/>
  <text x="72" y="34" font-family="Segoe UI, Arial, sans-serif" font-size="23" font-weight="800" fill="#FFFFFF" letter-spacing="1.2">HDFC BANK</text>
  <text x="73" y="51" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="700" fill="#FFE4E6" letter-spacing="1.1">PRODUCTS ANALYTICS</text>
</svg>"""

SIDEBAR_LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 250 56" width="250" height="56">
  <rect x="4" y="4" width="48" height="48" rx="4" fill="#ED232A"/>
  <rect x="24" y="4" width="8" height="48" fill="#FFFFFF"/>
  <rect x="4" y="24" width="48" height="8" fill="#FFFFFF"/>
  <rect x="14" y="14" width="28" height="28" fill="#FFFFFF"/>
  <rect x="19" y="19" width="18" height="18" fill="#004C8F"/>
  <text x="64" y="30" font-family="Segoe UI, Arial, sans-serif" font-size="20" font-weight="800" fill="#FFFFFF" letter-spacing="1">HDFC BANK</text>
  <text x="65" y="45" font-family="Segoe UI, Arial, sans-serif" font-size="9.5" font-weight="600" fill="#93C5FD" letter-spacing="1">RETAIL PRODUCTS • GROUP</text>
</svg>"""


DOLLAR_BILL_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 96" width="220" height="96">
  <rect x="2" y="2" width="216" height="92" rx="4" fill="#F2F1E4" stroke="#36593C" stroke-width="2.5"/>
  <rect x="7" y="7" width="206" height="82" rx="2" fill="none" stroke="#4D7352" stroke-width="1.2" stroke-dasharray="3 1.5"/>
  <rect x="11" y="11" width="198" height="74" fill="#E6EBDC" stroke="#2D4A32" stroke-width="1"/>
  <!-- Corner 100 numerals -->
  <text x="15" y="24" font-family="Georgia, serif" font-size="13" font-weight="800" fill="#2A4B30">100</text>
  <text x="180" y="24" font-family="Georgia, serif" font-size="13" font-weight="800" fill="#2A4B30">100</text>
  <text x="15" y="81" font-family="Georgia, serif" font-size="13" font-weight="800" fill="#2A4B30">100</text>
  <text x="176" y="81" font-family="Georgia, serif" font-size="14" font-weight="800" fill="#2A4B30">100</text>
  <!-- Top banner -->
  <text x="110" y="21" text-anchor="middle" font-family="Georgia, serif" font-size="6.5" font-weight="700" fill="#243E29" letter-spacing="0.8">THE UNITED STATES OF AMERICA</text>
  <text x="110" y="82" text-anchor="middle" font-family="Georgia, serif" font-size="6" font-weight="700" fill="#243E29" letter-spacing="0.9">ONE HUNDRED DOLLARS</text>
  <!-- Left Federal Reserve Seal -->
  <circle cx="42" cy="52" r="13" fill="none" stroke="#1F2937" stroke-width="1.5"/>
  <circle cx="42" cy="52" r="9.5" fill="none" stroke="#1F2937" stroke-width="0.9" stroke-dasharray="1.5 1"/>
  <text x="42" y="55" text-anchor="middle" font-family="Georgia, serif" font-size="9" font-weight="700" fill="#1F2937">C</text>
  <!-- Center Portrait Oval -->
  <ellipse cx="110" cy="49" rx="23" ry="26" fill="#D4DAC8" stroke="#2D4A32" stroke-width="1.6"/>
  <ellipse cx="110" cy="49" rx="19" ry="22" fill="#E3E7D8" stroke="#4D7352" stroke-width="0.8"/>
  <circle cx="110" cy="43" r="8.5" fill="#7D8873"/>
  <path d="M96 67 C98 56, 122 56, 124 67 Z" fill="#636E5B"/>
  <!-- Right Green Treasury Seal -->
  <circle cx="164" cy="50" r="11.5" fill="#2E7D4F" fill-opacity="0.28" stroke="#1E6B3E" stroke-width="1.4"/>
  <circle cx="164" cy="50" r="7.5" fill="none" stroke="#1E6B3E" stroke-width="1"/>
  <text x="164" y="53" text-anchor="middle" font-family="Georgia, serif" font-size="7" font-weight="800" fill="#165631">$</text>
  <!-- Serial lines -->
  <text x="148" y="34" font-family="Courier New, monospace" font-size="5.5" font-weight="700" fill="#1E6B3E">HC 20713965 A</text>
  <text x="27" y="70" font-family="Courier New, monospace" font-size="5.5" font-weight="700" fill="#1E6B3E">FF 35451646 C</text>
</svg>"""


def svg_to_data_uri(svg_text: str) -> str:
    """Encode inline SVG as a base64 data URI for reliable offline rendering."""
    encoded = base64.b64encode(svg_text.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


def build_flying_dollars_html() -> str:
    """Generate a lightweight pure-CSS animated layer of many realistic $100 dollar bills."""
    bill_uri = svg_to_data_uri(DOLLAR_BILL_SVG)
    # 48 staggered $100 bills: (left%, width_px, duration_s, delay_s, variant)
    specs = [
        (1, 96, 11, -1, "A"), (5, 78, 14, -6, "B"), (9, 116, 10, -9, "C"),
        (13, 84, 13, -3, "A"), (17, 104, 12, -11, "B"), (21, 74, 15, -4, "C"),
        (25, 122, 9.5, -7, "A"), (29, 82, 14, -2, "B"), (33, 110, 11.5, -10, "C"),
        (37, 88, 13, -5, "A"), (41, 100, 10.5, -8, "B"), (45, 76, 14.5, -12, "C"),
        (49, 118, 11, -4, "A"), (53, 80, 15, -9, "B"), (57, 106, 10, -1, "C"),
        (61, 92, 13.5, -6, "A"), (65, 114, 12, -10, "B"), (69, 78, 14, -3, "C"),
        (73, 102, 11, -7, "A"), (77, 86, 13, -5, "B"), (81, 120, 10.5, -13, "C"),
        (85, 76, 14, -14, "A"), (89, 108, 11.5, -8, "B"), (93, 90, 13, -11, "C"),
        (3, 72, 12.5, -15, "B"), (11, 94, 10.5, -12, "A"), (19, 112, 13.5, -7, "C"),
        (27, 80, 11, -14, "B"), (35, 98, 14.5, -3, "A"), (43, 86, 9.8, -9, "C"),
        (51, 116, 12.5, -11, "B"), (59, 74, 15, -2, "A"), (67, 104, 10.2, -13, "C"),
        (75, 90, 13, -4, "B"), (83, 112, 11.8, -10, "A"), (91, 82, 14.2, -6, "C"),
        (7, 105, 13, -5, "C"), (15, 75, 11, -8, "B"), (23, 95, 14, -1, "A"),
        (31, 118, 12, -12, "C"), (39, 82, 10, -6, "B"), (47, 102, 13.5, -14, "A"),
        (55, 88, 11.2, -3, "C"), (63, 124, 12.8, -8, "B"), (71, 78, 10.4, -15, "A"),
        (79, 98, 14, -9, "C"), (87, 84, 11.6, -2, "B"), (95, 108, 12.2, -11, "A"),
    ]
    nodes = [
        f'<img src="{bill_uri}" class="flying-bill fly-{var}" '
        f'style="left:{left}%;width:{width}px;animation-duration:{dur}s;animation-delay:{delay}s;" alt="">'
        for left, width, dur, delay, var in specs
    ]
    return f'<div class="dollar-sky" aria-hidden="true">{"".join(nodes)}</div>'


def inject_theme_and_layout() -> None:
    """Apply single-screen non-scrollable styling, HDFC colors, and flying dollar animation."""
    st.markdown(
        """
        <style>
        /* Hide default Streamlit chrome so everything fits cleanly in one viewport */
        #MainMenu, footer, header[data-testid="stHeader"] {
            visibility: hidden;
            height: 0px !important;
            min-height: 0px !important;
        }
        .stApp {
            background: radial-gradient(circle at 18% 12%, #E8F1FC 0%, #F4F7FC 48%, #FCEEEF 100%);
            color: #0F172A;
            overflow-x: hidden;
        }
        .main .block-container {
            padding: 0.42rem 0.9rem 0.35rem 0.9rem !important;
            max-width: 100% !important;
            position: relative;
            z-index: 2;
        }
        div[data-testid="stVerticalBlock"] {
            gap: 0.35rem !important;
        }
        /* Flying $100 Dollar Bills Animated Background */
        .dollar-sky {
            position: fixed;
            inset: 0;
            pointer-events: none;
            overflow: hidden;
            z-index: 0;
        }
        .flying-bill {
            position: fixed;
            bottom: -95px;
            height: auto;
            user-select: none;
            will-change: transform, opacity;
            border-radius: 3px;
            filter: drop-shadow(0 4px 10px rgba(15, 23, 42, 0.16));
        }
        @keyframes flyA {
            0%   { transform: translate3d(0px, 0vh, 0) rotate(-22deg) rotateY(0deg) scale(0.85); opacity: 0; }
            12%  { opacity: 0.45; }
            50%  { transform: translate3d(85px, -56vh, 0) rotate(18deg) rotateY(28deg) scale(1.06); opacity: 0.38; }
            88%  { opacity: 0.32; }
            100% { transform: translate3d(-45px, -118vh, 0) rotate(46deg) rotateY(0deg) scale(0.9); opacity: 0; }
        }
        @keyframes flyB {
            0%   { transform: translate3d(0px, 0vh, 0) rotate(18deg) rotateX(0deg) scale(0.9); opacity: 0; }
            14%  { opacity: 0.42; }
            50%  { transform: translate3d(-95px, -58vh, 0) rotate(-24deg) rotateX(24deg) scale(1.08); opacity: 0.36; }
            88%  { opacity: 0.30; }
            100% { transform: translate3d(65px, -118vh, 0) rotate(-52deg) rotateX(0deg) scale(0.92); opacity: 0; }
        }
        @keyframes flyC {
            0%   { transform: translate3d(0px, 0vh, 0) rotate(-10deg) scale(0.8); opacity: 0; }
            12%  { opacity: 0.40; }
            55%  { transform: translate3d(125px, -62vh, 0) rotate(28deg) rotateY(-26deg) scale(1.04); opacity: 0.35; }
            90%  { opacity: 0.28; }
            100% { transform: translate3d(175px, -120vh, 0) rotate(56deg) scale(0.88); opacity: 0; }
        }
        .fly-A { animation-name: flyA; animation-timing-function: linear; animation-iteration-count: infinite; }
        .fly-B { animation-name: flyB; animation-timing-function: linear; animation-iteration-count: infinite; }
        .fly-C { animation-name: flyC; animation-timing-function: linear; animation-iteration-count: infinite; }

        /* Dark Executive Sidebar (matching reference aesthetic) */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0D1526 0%, #0B1E3D 60%, #111827 100%);
            border-right: 2px solid #ED232A;
            z-index: 3;
        }
        section[data-testid="stSidebar"] .block-container {
            padding: 0.6rem 0.75rem !important;
        }
        section[data-testid="stSidebar"] * {
            color: #E2E8F0;
        }
        section[data-testid="stSidebar"] [data-baseweb="select"] > div,
        section[data-testid="stSidebar"] input {
            background-color: #162238 !important;
            border-color: #2A3C5E !important;
            color: #F8FAFC !important;
            min-height: 32px !important;
            font-size: 0.80rem !important;
        }
        section[data-testid="stSidebar"] .stButton > button {
            width: 100%;
            background: #1B2A47;
            border: 1px solid #ED232A;
            color: #FFFFFF;
            font-weight: 700;
            border-radius: 8px;
            padding: 0.28rem 0.5rem;
            font-size: 0.80rem;
        }
        section[data-testid="stSidebar"] .stButton > button:hover {
            background: #ED232A;
            color: #FFFFFF;
        }
        .sidebar-selection-card {
            background: rgba(15, 29, 54, 0.92);
            border: 1px solid #2C4166;
            border-left: 3px solid #ED232A;
            border-radius: 8px;
            padding: 8px 10px;
            margin-top: 6px;
            font-size: 0.74rem;
            line-height: 1.35;
        }
        /* Top HDFC Banner with Logo in Upper Right */
        .hdfc-top-banner {
            background: linear-gradient(95deg, #002E5D 0%, #004C8F 58%, #C8102E 100%);
            border-radius: 12px;
            padding: 8px 18px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            box-shadow: 0 6px 18px rgba(0, 46, 93, 0.18);
            margin-bottom: 2px;
        }
        .hdfc-banner-left {
            display: flex;
            flex-direction: column;
        }
        .hdfc-banner-title {
            color: #FFFFFF;
            font-size: 1.18rem;
            font-weight: 800;
            line-height: 1.15;
            letter-spacing: 0.2px;
        }
        .hdfc-banner-sub {
            color: #DBEAFE;
            font-size: 0.74rem;
            margin-top: 2px;
        }
        .hdfc-banner-right {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .hdfc-pill-badge {
            background: rgba(255, 255, 255, 0.16);
            border: 1px solid rgba(255, 255, 255, 0.28);
            color: #FFFFFF;
            font-size: 0.70rem;
            font-weight: 600;
            padding: 3px 9px;
            border-radius: 999px;
            white-space: nowrap;
        }
        /* Compact Tab Buttons */
        div[data-testid="stRadio"] > div {
            flex-direction: row !important;
            gap: 8px !important;
        }
        div[data-testid="stRadio"] label {
            background: rgba(255, 255, 255, 0.92);
            border: 1px solid #CBD5E1;
            border-radius: 8px;
            padding: 3px 12px !important;
            font-size: 0.78rem !important;
            font-weight: 700 !important;
            color: #0F172A !important;
            cursor: pointer;
        }
        div[data-testid="stRadio"] label[data-checked="true"],
        div[data-testid="stRadio"] label:has(input:checked) {
            background: linear-gradient(90deg, #004C8F, #ED232A) !important;
            color: #FFFFFF !important;
            border-color: transparent !important;
        }
        div[data-testid="stRadio"] label > div:first-child {
            display: none !important;
        }
        /* KPI Strip */
        .kpi-card {
            background: rgba(255, 255, 255, 0.85);
            backdrop-filter: blur(4px);
            border: 1px solid #D5E0EE;
            border-left: 4px solid #004C8F;
            border-radius: 10px;
            padding: 7px 12px;
            box-shadow: 0 3px 10px rgba(15, 23, 42, 0.06);
        }
        .kpi-card.red { border-left-color: #ED232A; }
        .kpi-card.green { border-left-color: #0E9F6E; }
        .kpi-label {
            font-size: 0.66rem;
            font-weight: 700;
            color: #64748B;
            text-transform: uppercase;
            letter-spacing: 0.4px;
        }
        .kpi-val {
            font-size: 1.24rem;
            font-weight: 800;
            color: #0B2545;
            line-height: 1.15;
            margin-top: 1px;
        }
        .kpi-val.red { color: #C8102E; }
        .kpi-val.green { color: #059669; }
        .kpi-sub {
            font-size: 0.65rem;
            color: #64748B;
            margin-top: 1px;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        /* Chart Card Container */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: rgba(255, 255, 255, 0.85) !important;
            backdrop-filter: blur(4px);
            border: 1px solid #D4DFED !important;
            border-radius: 11px !important;
            padding: 0.30rem 0.55rem 0.25rem 0.55rem !important;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
        }
        .chart-pill-title {
            background: linear-gradient(90deg, #004C8F 0%, #1D4ED8 55%, #ED232A 100%);
            color: #FFFFFF;
            font-size: 0.76rem;
            font-weight: 700;
            padding: 3px 10px;
            border-radius: 999px;
            margin-bottom: 3px;
            display: block;
        }
        /* Ultra-compact inline chart filter selectboxes */
        .main [data-baseweb="select"] > div {
            min-height: 27px !important;
            font-size: 0.73rem !important;
            background-color: rgba(248, 250, 252, 0.95) !important;
        }
        .main label[data-testid="stWidgetLabel"] p {
            font-size: 0.66rem !important;
            font-weight: 600 !important;
            color: #475569 !important;
            margin-bottom: 0px !important;
        }
        .chart-note {
            font-size: 0.64rem;
            color: #64748B;
            margin-top: -4px;
            line-height: 1.15;
        }
        /* Key Takeaways Card */
        .takeaway-item {
            display: flex;
            align-items: flex-start;
            gap: 7px;
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 7px;
            padding: 5px 8px;
            margin-bottom: 5px;
            font-size: 0.71rem;
            line-height: 1.25;
            color: #1E293B;
        }
        .takeaway-num {
            background: #ED232A;
            color: #FFFFFF;
            font-weight: 800;
            font-size: 0.66rem;
            min-width: 17px;
            height: 17px;
            border-radius: 50%;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            margin-top: 1px;
        }
        /* Bottom Dark Overall Insight Bar */
        .insight-footer {
            background: #0F172A;
            color: #F8FAFC;
            border-left: 4px solid #ED232A;
            border-radius: 8px;
            padding: 6px 12px;
            font-size: 0.72rem;
            margin-top: 2px;
            box-shadow: 0 3px 10px rgba(15, 23, 42, 0.16);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(build_flying_dollars_html(), unsafe_allow_html=True)


@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load products, customers, and rolled-up account balances per SQL cleaning rules."""
    products = pd.read_csv(DATA_DIR / "products.csv")
    customers = pd.read_csv(DATA_DIR / "customers.csv")
    accounts = pd.read_csv(DATA_DIR / "accounts.csv")

    acct_summary = (
        accounts.groupby("customer_id", as_index=False)
        .agg(n_accounts=("account_id", "count"), total_balance_inr=("balance_inr", "sum"))
    )
    customers = customers.merge(acct_summary, on="customer_id", how="left")
    customers["n_accounts"] = customers["n_accounts"].fillna(0).astype(int)
    customers["total_balance_inr"] = customers["total_balance_inr"].fillna(0).astype(float)
    customers["churn_status"] = customers["is_churned"].map({0: "Active", 1: "Churned"})

    products["start_date"] = pd.to_datetime(products["start_date"], errors="coerce")
    customers["join_date"] = pd.to_datetime(customers["join_date"], errors="coerce")
    customers["churn_date"] = pd.to_datetime(customers["churn_date"], errors="coerce")

    df = products.merge(customers, on="customer_id", how="left")
    df["category"] = df["product"].map(PRODUCT_CATEGORY_MAP).fillna("Other")
    df["is_loan_product"] = df["product"].isin(LOAN_PRODUCTS)
    df["after_churn"] = (
        (df["is_churned"] == 1)
        & df["churn_date"].notna()
        & (df["start_date"] > df["churn_date"])
    )
    df["start_ym"] = df["start_date"].dt.to_period("M").astype(str)
    df["start_year"] = df["start_date"].dt.year
    return df, customers


def apply_chart_filters(
    base_df: pd.DataFrame,
    sidebar_mask: pd.Series,
    segment_val: str = "Use sidebar",
    state_val: str = "Use sidebar",
    income_val: str = "All",
    status_val: str = "All",
    product_val: str = "Use sidebar",
    age_val: str = "All",
) -> pd.DataFrame:
    """Apply per-chart inline overrides on top of sidebar or full dataset."""
    df = base_df.copy()
    mask = pd.Series(True, index=df.index)

    # Sidebar-linked defaults can be overridden by chart-specific selectors
    if segment_val == "Use sidebar" and state_val == "Use sidebar" and product_val == "Use sidebar":
        mask &= sidebar_mask
    else:
        if segment_val == "Use sidebar":
            mask &= df["segment"].isin(st.session_state["sb_seg_list"])
        elif segment_val != "All":
            mask &= df["segment"] == segment_val

        if state_val == "Use sidebar":
            mask &= df["state"].isin(st.session_state["sb_state_list"])
        elif state_val != "All":
            mask &= df["state"] == state_val

        if product_val == "Use sidebar":
            mask &= df["product"].isin(st.session_state["sb_prod_list"])
        elif product_val != "All":
            mask &= df["product"] == product_val

        mask &= df["start_date"].between(
            st.session_state["sb_start_dt"], st.session_state["sb_end_dt"]
        )

    if income_val != "All":
        mask &= df["income_band"] == income_val
    if status_val != "All":
        mask &= df["churn_status"] == status_val
    if age_val != "All":
        mask &= df["age_band"] == age_val

    return df[mask]


def compact_layout(fig: go.Figure, height: int = 225) -> go.Figure:
    """Standardize compact transparent Plotly styling for single-screen fit."""
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,0.45)",
        font=dict(family="Segoe UI, Arial, sans-serif", size=10.5, color="#0F172A"),
        margin=dict(l=8, r=8, t=22, b=8),
    )
    return fig


def render_kpi_card(col, title: str, value: str, sub: str, accent: str = "") -> None:
    """Render a compact executive KPI card."""
    col.markdown(
        f"""
        <div class="kpi-card {accent}">
            <div class="kpi-label">{title}</div>
            <div class="kpi-val {accent}">{value}</div>
            <div class="kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------- INITIALIZE THEME & DATA ----------------
inject_theme_and_layout()

try:
    raw_df, customers_df = load_data()
except Exception as exc:
    st.error(f"Could not load project CSVs: {exc}")
    st.stop()

min_d = raw_df["start_date"].min().date()
max_d = raw_df["start_date"].max().date()
all_products = sorted(raw_df["product"].dropna().unique())
all_segments = sorted(raw_df["segment"].dropna().unique())
all_states = sorted(raw_df["state"].dropna().unique())
all_incomes = sorted(raw_df["income_band"].dropna().unique())
all_ages = sorted(raw_df["age_band"].dropna().unique())

# ---------------- SIDEBAR MAIN FILTERS ----------------
sidebar_logo_uri = svg_to_data_uri(SIDEBAR_LOGO_SVG)
st.sidebar.markdown(
    f'<img src="{sidebar_logo_uri}" style="width:100%;max-width:225px;margin-bottom:4px;">',
    unsafe_allow_html=True,
)
st.sidebar.markdown("**Main Filters**")

def reset_sidebar_filters() -> None:
    st.session_state["sb_dates"] = (min_d, max_d)
    st.session_state["sb_prod"] = "All"
    st.session_state["sb_seg"] = "All"
    st.session_state["sb_state"] = "All"
    st.session_state["sb_scope"] = "Clean v_holdings (Excl. Loans)"

sb_dates = st.sidebar.date_input("Date range", value=(min_d, max_d), min_value=min_d, max_value=max_d, key="sb_dates")
sb_prod = st.sidebar.selectbox("Product", ["All"] + all_products, key="sb_prod")
sb_seg = st.sidebar.selectbox("Customer Segment", ["All"] + all_segments, key="sb_seg")
sb_state = st.sidebar.selectbox("State", ["All"] + all_states, key="sb_state")
sb_scope = st.sidebar.selectbox(
    "Data Scope (sql/04_holdings.sql)",
    ["Clean v_holdings (Excl. Loans)", "All Raw products.csv"],
    key="sb_scope",
)
st.sidebar.button("↺ Reset filters", on_click=reset_sidebar_filters)

if isinstance(sb_dates, (tuple, list)) and len(sb_dates) == 2:
    start_dt, end_dt = pd.to_datetime(sb_dates[0]), pd.to_datetime(sb_dates[1])
else:
    start_dt, end_dt = pd.to_datetime(min_d), pd.to_datetime(max_d)

scoped_df = raw_df if sb_scope == "All Raw products.csv" else raw_df[~raw_df["is_loan_product"]].copy()
scoped_products = sorted(scoped_df["product"].dropna().unique())

st.session_state["sb_prod_list"] = scoped_products if sb_prod == "All" else [sb_prod]
st.session_state["sb_seg_list"] = all_segments if sb_seg == "All" else [sb_seg]
st.session_state["sb_state_list"] = all_states if sb_state == "All" else [sb_state]
st.session_state["sb_start_dt"] = start_dt
st.session_state["sb_end_dt"] = end_dt

sidebar_mask = (
    scoped_df["product"].isin(st.session_state["sb_prod_list"])
    & scoped_df["segment"].isin(st.session_state["sb_seg_list"])
    & scoped_df["state"].isin(st.session_state["sb_state_list"])
    & scoped_df["start_date"].between(start_dt, end_dt)
)
sb_df = scoped_df[sidebar_mask]

st.sidebar.markdown(
    f"""
    <div class="sidebar-selection-card">
        <div style="color:#93C5FD;font-weight:700;font-size:0.68rem;letter-spacing:0.6px;">CURRENT SELECTION</div>
        <div style="color:#FBBF24;font-weight:700;margin-top:2px;">{sb_prod} • {sb_seg} • {sb_state}</div>
        <div style="font-size:1.25rem;font-weight:800;color:#FFFFFF;margin-top:3px;">{len(sb_df):,}</div>
        <div style="color:#CBD5E1;">Holdings ({sb_df['customer_id'].nunique():,} customers)</div>
    </div>
    <div style="margin-top:8px;font-size:0.69rem;color:#94A3B8;line-height:1.35;">
        Source: <code>data/products.csv</code><br>
        Customer table: {len(customers_df):,} customers
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------- TOP BANNER (UPPER RIGHT HDFC LOGO) ----------------
banner_logo_svg = (
    (ASSETS_DIR / "hdfc_logo.svg").read_text(encoding="utf-8")
    if (ASSETS_DIR / "hdfc_logo.svg").exists()
    else INLINE_HDFC_LOGO_SVG
)
# Render banner with white pill logo on the upper right as requested
banner_logo_uri = svg_to_data_uri(banner_logo_svg)
st.markdown(
    f"""
    <div class="hdfc-top-banner">
        <div class="hdfc-banner-left">
            <div class="hdfc-banner-title">HDFC Retail Banking Analytics — Products Dashboard</div>
            <div class="hdfc-banner-sub">Product Penetration, Balance Gap &amp; Cross-Sell Portfolio | Synthetic Training Data</div>
        </div>
        <div class="hdfc-banner-right">
            <span class="hdfc-pill-badge">📅 {start_dt.strftime('%d %b %Y')} – {end_dt.strftime('%d %b %Y')}</span>
            <span class="hdfc-pill-badge">🟢 {sb_scope.split(' ')[0]} Mode</span>
            <div style="background:#FFFFFF;padding:4px 10px;border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,0.2);">
                <img src="{banner_logo_uri}" alt="HDFC Bank Logo" style="height:36px;display:block;">
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------- SINGLE-SCREEN PAGE SWITCHER ----------------
active_view = st.radio(
    "Dashboard View",
    ["📊 Products Overview", "🔎 Product Deep Dive"],
    horizontal=True,
    label_visibility="collapsed",
)

# ==============================================================================
# VIEW 1: PRODUCTS OVERVIEW (SINGLE VIEWPORT, NO SCROLL)
# ==============================================================================
if active_view == "📊 Products Overview":
    # Row 1: 3 Compact KPIs
    cust_ids = sb_df["customer_id"].unique()
    sub_cust = customers_df[customers_df["customer_id"].isin(cust_ids)]
    avg_bal_actual = sub_cust["total_balance_inr"].mean() if not sub_cust.empty else 0.0
    avg_bal_stated = sub_cust["avg_monthly_balance_inr"].mean() if not sub_cust.empty else 0.0
    retention_rate = (1 - sub_cust["is_churned"].mean()) * 100 if not sub_cust.empty else 0.0
    after_churn_n = int(sb_df["after_churn"].sum())

    k1, k2, k3 = st.columns(3)
    render_kpi_card(
        k1,
        "Total Product Holdings",
        f"{len(sb_df):,}",
        f"{sb_df['customer_id'].nunique():,} unique customers • {sb_df['product'].nunique()} products",
        "red",
    )
    render_kpi_card(
        k2,
        "Actual Avg Balance / Customer",
        f"₹{avg_bal_actual:,.0f}",
        f"Stated avg: ₹{avg_bal_stated:,.0f} (Gap: +₹{avg_bal_actual - avg_bal_stated:,.0f})",
        "",
    )
    render_kpi_card(
        k3,
        "Customer Retention Rate",
        f"{retention_rate:.1f}%",
        f"Post-churn holdings flagged: {after_churn_n:,} (sql/04_holdings.sql)",
        "green",
    )

    # Row 2: Chart 1 (Dumbbell Balance Gap) & Chart 2 (Nested Concentric Donut)
    r2_c1, r2_c2 = st.columns([1.15, 1.0])

    with r2_c1:
        with st.container(border=True):
            st.markdown('<span class="chart-pill-title">1. Product-wise Actual vs Stated Balance Gap (Dumbbell Chart)</span>', unsafe_allow_html=True)
            f1a, f1b, f1c, f1d = st.columns(4)
            c1_seg = f1a.selectbox("Segment", ["Use sidebar", "All"] + all_segments, key="c1_seg")
            c1_state = f1b.selectbox("State", ["Use sidebar", "All"] + all_states, key="c1_state")
            c1_status = f1c.selectbox("Status", ["All", "Active", "Churned"], key="c1_status")
            c1_gap = f1d.selectbox("Gap view", ["All products", "Gap > ₹10.8k", "Top 5 gap"], key="c1_gap")

            d1 = apply_chart_filters(scoped_df, sidebar_mask, segment_val=c1_seg, state_val=c1_state, status_val=c1_status)
            if not d1.empty:
                gap_df = (
                    d1.groupby("product", as_index=False)
                    .agg(stated=("avg_monthly_balance_inr", "mean"), actual=("total_balance_inr", "mean"))
                )
                gap_df["gap"] = gap_df["actual"] - gap_df["stated"]
                if c1_gap == "Gap > ₹10.8k":
                    gap_df = gap_df[gap_df["gap"] > 10800]
                elif c1_gap == "Top 5 gap":
                    gap_df = gap_df.nlargest(5, "gap")
                gap_df = gap_df.sort_values("actual", ascending=True)

                fig1 = go.Figure()
                for _, row in gap_df.iterrows():
                    line_color = HDFC_GREEN if row["gap"] >= 0 else HDFC_RED
                    fig1.add_trace(
                        go.Scatter(
                            x=[row["stated"], row["actual"]],
                            y=[row["product"], row["product"]],
                            mode="lines",
                            line=dict(color=line_color, width=3),
                            showlegend=False,
                            hoverinfo="skip",
                        )
                    )
                fig1.add_trace(
                    go.Scatter(
                        x=gap_df["stated"], y=gap_df["product"],
                        mode="markers", name="Stated Avg Balance",
                        marker=dict(color=HDFC_NAVY, size=9),
                    )
                )
                fig1.add_trace(
                    go.Scatter(
                        x=gap_df["actual"], y=gap_df["product"],
                        mode="markers+text", name="Actual Total Balance",
                        marker=dict(color=HDFC_RED, size=9),
                        text=[f"+₹{g:,.0f}" for g in gap_df["gap"]],
                        textposition="middle right",
                        textfont=dict(size=9, color=HDFC_GREEN),
                    )
                )
                fig1.update_layout(
                    legend=dict(orientation="h", y=1.13, x=0.5, xanchor="center", font=dict(size=9.5)),
                    xaxis=dict(title=None, tickprefix="₹", gridcolor="#E2E8F0"),
                    yaxis=dict(title=None),
                    margin=dict(l=6, r=54, t=24, b=8),
                )
                st.plotly_chart(compact_layout(fig1, 212), use_container_width=True)
            else:
                st.info("No records match Chart 1 filters.")
            st.markdown('<div class="chart-note">Navy = stated avg_monthly_balance_inr; Red = actual rolled-up total_balance_inr across accounts (sql/02_total_balance.sql).</div>', unsafe_allow_html=True)

    with r2_c2:
        with st.container(border=True):
            st.markdown('<span class="chart-pill-title">2. Customer Share vs Product Category Share (Nested Donut)</span>', unsafe_allow_html=True)
            f2a, f2b, f2c, f2d = st.columns(4)
            c2_state = f2a.selectbox("State", ["Use sidebar", "All"] + all_states, key="c2_state")
            c2_inc = f2b.selectbox("Income", ["All"] + all_incomes, key="c2_inc")
            c2_status = f2c.selectbox("Status", ["All", "Active", "Churned"], key="c2_status")
            c2_dim = f2d.selectbox("Inner ring", ["Segment", "Age Band", "Churn Status"], key="c2_dim")

            d2 = apply_chart_filters(scoped_df, sidebar_mask, state_val=c2_state, income_val=c2_inc, status_val=c2_status)
            if not d2.empty:
                dim_col = {"Segment": "segment", "Age Band": "age_band", "Churn Status": "churn_status"}[c2_dim]
                inner = d2.groupby(dim_col, as_index=False)["customer_id"].nunique()
                outer = d2.groupby("category", as_index=False)["holding_id"].count()

                fig2 = go.Figure()
                fig2.add_trace(
                    go.Pie(
                        labels=inner[dim_col],
                        values=inner["customer_id"],
                        hole=0.38,
                        domain=dict(x=[0.22, 0.78], y=[0.18, 0.82]),
                        textinfo="percent",
                        textfont=dict(size=9, color="#FFFFFF"),
                        marker=dict(colors=[HDFC_BLUE, "#2563EB", HDFC_RED, "#F59E0B", "#0E9F6E", "#64748B"]),
                        name=c2_dim,
                        showlegend=True,
                    )
                )
                fig2.add_trace(
                    go.Pie(
                        labels=outer["category"],
                        values=outer["holding_id"],
                        hole=0.66,
                        domain=dict(x=[0.06, 0.94], y=[0.0, 1.0]),
                        textinfo="label+percent",
                        textfont=dict(size=9.5),
                        marker=dict(colors=[HDFC_NAVY, HDFC_RED, "#0284C7", "#10B981"]),
                        name="Category",
                        showlegend=False,
                    )
                )
                fig2.update_layout(
                    legend=dict(orientation="h", y=1.14, x=0.5, xanchor="center", font=dict(size=8.8)),
                    margin=dict(l=4, r=4, t=22, b=4),
                )
                st.plotly_chart(compact_layout(fig2, 212), use_container_width=True)
            else:
                st.info("No records match Chart 2 filters.")
            st.markdown('<div class="chart-note">Inner ring = customer share by selected dimension; Outer ring = holdings share by product category.</div>', unsafe_allow_html=True)

    # Row 3: Chart 3 (Balance Contribution Funnel) & Key Takeaways Card
    r3_left, r3_right = st.columns([2.1, 1.0])

    with r3_left:
        with st.container(border=True):
            st.markdown('<span class="chart-pill-title">3. Wealth & Holdings Contribution Across Customer Tiers (Funnel Chart)</span>', unsafe_allow_html=True)
            f3a, f3b, f3c, f3d = st.columns(4)
            c3_prod = f3a.selectbox("Product", ["Use sidebar", "All"] + scoped_products, key="c3_prod")
            c3_seg = f3b.selectbox("Segment", ["Use sidebar", "All"] + all_segments, key="c3_seg")
            c3_state = f3c.selectbox("State", ["Use sidebar", "All"] + all_states, key="c3_state")
            c3_rank = f3d.selectbox("Rank tiers by", ["Total Balance (₹)", "Avg Monthly Balance (₹)"], key="c3_rank")

            d3 = apply_chart_filters(scoped_df, sidebar_mask, segment_val=c3_seg, state_val=c3_state, product_val=c3_prod)
            if not d3.empty and d3["customer_id"].nunique() >= 8:
                rank_col = "total_balance_inr" if c3_rank.startswith("Total") else "avg_monthly_balance_inr"
                cust_u = d3.drop_duplicates("customer_id").sort_values(rank_col, ascending=False).reset_index(drop=True)
                cust_u["tier"] = pd.qcut(cust_u.index, 8, labels=[f"Decile {i}" for i in range(1, 9)])
                t_sum = cust_u.groupby("tier", observed=False)[rank_col].sum().reset_index()
                t_sum["pct"] = t_sum[rank_col] / t_sum[rank_col].sum() * 100

                fig3 = go.Figure(
                    go.Funnel(
                        y=t_sum["tier"],
                        x=t_sum["pct"],
                        text=[f"{v:.1f}%" for v in t_sum["pct"]],
                        textinfo="text",
                        textfont=dict(color="#FFFFFF", size=10, family="Segoe UI"),
                        marker=dict(
                            color=["#991B1B", "#B91C1C", "#C8102E", "#DC2626", "#E11D48", "#004C8F", "#1D4ED8", "#3B82F6"]
                        ),
                    )
                )
                fig3.update_layout(margin=dict(l=8, r=8, t=6, b=4))
                st.plotly_chart(compact_layout(fig3, 185), use_container_width=True)
                top1_pct = float(t_sum.iloc[0]["pct"])
                top3_pct = float(t_sum.iloc[:3]["pct"].sum())
            else:
                st.info("Not enough customers in selection for 8-tier funnel.")
                top1_pct, top3_pct = 0.0, 0.0
            st.markdown('<div class="chart-note">Customers ranked highest to lowest into 8 equal tiers; bars show % share of cumulative customer balance.</div>', unsafe_allow_html=True)

    with r3_right:
        with st.container(border=True):
            st.markdown('<span class="chart-pill-title">📌 Key Takeaways</span>', unsafe_allow_html=True)
            top_prod = sb_df["product"].value_counts().idxmax() if not sb_df.empty else "N/A"
            top_prod_n = int(sb_df["product"].value_counts().max()) if not sb_df.empty else 0
            multi_pct = (sub_cust["num_products"] >= 2).mean() * 100 if not sub_cust.empty else 0.0
            churn_1 = sub_cust.loc[sub_cust["num_products"] == 1, "is_churned"].mean() * 100 if (sub_cust["num_products"] == 1).any() else 0.0
            churn_5p = sub_cust.loc[sub_cust["num_products"] >= 5, "is_churned"].mean() * 100 if (sub_cust["num_products"] >= 5).any() else 0.0

            st.markdown(
                f"""
                <div class="takeaway-item"><span class="takeaway-num">1</span>
                    <div><b>{top_prod}</b> leads the portfolio with <b>{top_prod_n:,}</b> active holdings in current scope.</div>
                </div>
                <div class="takeaway-item"><span class="takeaway-num">2</span>
                    <div>Top balance decile holds <b>{top1_pct:.1f}%</b> of balance; top 3 tiers concentrate <b>{top3_pct:.1f}%</b>.</div>
                </div>
                <div class="takeaway-item"><span class="takeaway-num">3</span>
                    <div>Multi-product depth reduces churn: 1-product churn is <b>{churn_1:.1f}%</b> vs <b>{churn_5p:.1f}%</b> for 5+ products.</div>
                </div>
                <div class="takeaway-item"><span class="takeaway-num">4</span>
                    <div><b>{multi_pct:.1f}%</b> of customers hold 2+ products; <b>{after_churn_n:,}</b> post-churn holdings flagged.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown(
        f'<div class="insight-footer"><b>Overall Insight:</b> {top_prod} anchors penetration ({top_prod_n:,} holdings), '
        f'actual total balances exceed stated averages by +₹{avg_bal_actual - avg_bal_stated:,.0f}/customer, '
        f'and the top 3 wealth tiers hold {top3_pct:.1f}% of total deposits.</div>',
        unsafe_allow_html=True,
    )

# ==============================================================================
# VIEW 2: PRODUCT DEEP DIVE (2x2 UNIQUE CHARTS, NO SCROLL)
# ==============================================================================
else:
    top_l, top_r = st.columns([3.0, 1.1])
    with top_r:
        selected_product = st.selectbox(
            "Product selector",
            scoped_products,
            index=scoped_products.index("Fixed Deposit") if "Fixed Deposit" in scoped_products else 0,
            key="deep_prod_sel",
        )
    with top_l:
        sel_df = sb_df[sb_df["product"] == selected_product]
        sel_cust = customers_df[customers_df["customer_id"].isin(sel_df["customer_id"].unique())]
        sel_ret = (1 - sel_cust["is_churned"].mean()) * 100 if not sel_cust.empty else 0.0
        sel_bal = sel_cust["total_balance_inr"].sum() if not sel_cust.empty else 0.0

        dk1, dk2, dk3 = st.columns(3)
        render_kpi_card(dk1, f"{selected_product} Customers", f"{len(sel_cust):,}", "Unique holding customers in selection", "")
        render_kpi_card(dk2, "Total Balance Exposure", f"₹{sel_bal / 1e7:,.2f} Cr", f"Avg ₹{sel_cust['total_balance_inr'].mean() if not sel_cust.empty else 0:,.0f} / customer", "red")
        render_kpi_card(dk3, "Product Retention Rate", f"{sel_ret:.1f}%", f"Avg products/holder: {sel_cust['num_products'].mean() if not sel_cust.empty else 0:.2f}", "green")

    # 2x2 Grid of 4 Unique Charts: Sunburst, Waterfall, Dual Gauges, Sankey
    g_r1_c1, g_r1_c2 = st.columns(2)

    with g_r1_c1:
        with st.container(border=True):
            st.markdown('<span class="chart-pill-title">4. Hierarchy Breakdown: Category → Product → Segment (Sunburst)</span>', unsafe_allow_html=True)
            f4a, f4b, f4c, f4d = st.columns(4)
            c4_state = f4a.selectbox("State", ["Use sidebar", "All"] + all_states, key="c4_state")
            c4_inc = f4b.selectbox("Income", ["All"] + all_incomes, key="c4_inc")
            c4_status = f4c.selectbox("Status", ["All", "Active", "Churned"], key="c4_status")
            c4_size = f4d.selectbox("Size by", ["Holdings Count", "Total Balance"], key="c4_size")

            d4 = apply_chart_filters(scoped_df, sidebar_mask, state_val=c4_state, income_val=c4_inc, status_val=c4_status)
            if not d4.empty:
                val_col = "holding_id" if c4_size == "Holdings Count" else "total_balance_inr"
                agg_fn = "count" if c4_size == "Holdings Count" else "sum"
                sb_agg = d4.groupby(["category", "product", "segment"], as_index=False)[val_col].agg(agg_fn)

                ids, labels, parents, values, colors = [], [], [], [], []
                cat_vals = sb_agg.groupby("category")[val_col].sum()
                for cat, v in cat_vals.items():
                    ids.append(cat); labels.append(cat); parents.append(""); values.append(float(v))
                    colors.append(HDFC_BLUE if cat == "Core Banking" else (HDFC_RED if cat == "Wealth & Invest" else "#0284C7"))

                prod_vals = sb_agg.groupby(["category", "product"])[val_col].sum()
                for (cat, prod), v in prod_vals.items():
                    ids.append(f"{cat}|{prod}"); labels.append(prod); parents.append(cat); values.append(float(v))
                    colors.append("#F59E0B" if prod == selected_product else "#60A5FA")

                for _, r in sb_agg.iterrows():
                    ids.append(f"{r['category']}|{r['product']}|{r['segment']}")
                    labels.append(r["segment"])
                    parents.append(f"{r['category']}|{r['product']}")
                    values.append(float(r[val_col]))
                    colors.append("#FCD34D" if r["product"] == selected_product else "#BFDBFE")

                fig4 = go.Figure(
                    go.Sunburst(
                        ids=ids, labels=labels, parents=parents, values=values,
                        branchvalues="total",
                        marker=dict(colors=colors, line=dict(color="#FFFFFF", width=1)),
                        maxdepth=2,
                        textfont=dict(size=10),
                    )
                )
                fig4.update_layout(margin=dict(l=4, r=4, t=6, b=4))
                st.plotly_chart(compact_layout(fig4, 200), use_container_width=True)
            else:
                st.info("No data matches Sunburst filters.")
            st.markdown(f'<div class="chart-note">Selected product ({selected_product}) is highlighted in gold; inner ring = Category, outer = Product/Segment.</div>', unsafe_allow_html=True)

    with g_r1_c2:
        with st.container(border=True):
            st.markdown('<span class="chart-pill-title">5. Monthly Onboarding Momentum (Waterfall Chart)</span>', unsafe_allow_html=True)
            f5a, f5b, f5c, f5d = st.columns(4)
            c5_seg = f5a.selectbox("Segment", ["Use sidebar", "All"] + all_segments, key="c5_seg")
            c5_state = f5b.selectbox("State", ["Use sidebar", "All"] + all_states, key="c5_state")
            c5_inc = f5c.selectbox("Income", ["All"] + all_incomes, key="c5_inc")
            c5_scope = f5d.selectbox("Product scope", ["Selected product", "All products"], key="c5_scope")

            d5 = apply_chart_filters(
                scoped_df, sidebar_mask, segment_val=c5_seg, state_val=c5_state, income_val=c5_inc,
                product_val=selected_product if c5_scope == "Selected product" else "Use sidebar"
            )
            if not d5.empty:
                m_counts = d5.groupby("start_ym")["holding_id"].count().sort_index().tail(6)
                if len(m_counts) >= 2:
                    x_labels = list(m_counts.index)
                    vals = list(m_counts.values)
                    deltas = [int(vals[0])] + [int(vals[i] - vals[i - 1]) for i in range(1, len(vals))]
                    measures = ["absolute"] + ["relative"] * (len(vals) - 1)
                    texts = [f"{vals[0]:,}"] + [f"{d:+,}" for d in deltas[1:]]

                    fig5 = go.Figure(
                        go.Waterfall(
                            x=x_labels,
                            y=deltas,
                            measure=measures,
                            text=texts,
                            textposition="outside",
                            textfont=dict(size=9.5),
                            increasing=dict(marker=dict(color=HDFC_GREEN)),
                            decreasing=dict(marker=dict(color=HDFC_RED)),
                            totals=dict(marker=dict(color=HDFC_NAVY)),
                            connector=dict(line=dict(color="#94A3B8", width=1, dash="dot")),
                        )
                    )
                    fig5.update_layout(
                        xaxis=dict(title=None),
                        yaxis=dict(title="Holdings", gridcolor="#E2E8F0"),
                        margin=dict(l=8, r=8, t=18, b=6),
                    )
                    st.plotly_chart(compact_layout(fig5, 200), use_container_width=True)
                else:
                    st.info("Need at least 2 months for Waterfall.")
            else:
                st.info("No data matches Waterfall filters.")
            st.markdown('<div class="chart-note">First bar = starting month volume; green/red bars = month-over-month onboarding delta over last 6 months.</div>', unsafe_allow_html=True)

    g_r2_c1, g_r2_c2 = st.columns(2)

    with g_r2_c1:
        with st.container(border=True):
            st.markdown('<span class="chart-pill-title">6. Multi-Product Penetration & Active Health (Dual Gauges)</span>', unsafe_allow_html=True)
            f6a, f6b, f6c, f6d = st.columns(4)
            c6_seg = f6a.selectbox("Segment", ["Use sidebar", "All"] + all_segments, key="c6_seg")
            c6_state = f6b.selectbox("State", ["Use sidebar", "All"] + all_states, key="c6_state")
            c6_inc = f6c.selectbox("Income", ["All"] + all_incomes, key="c6_inc")
            c6_age = f6d.selectbox("Age Band", ["All"] + all_ages, key="c6_age")

            d6 = apply_chart_filters(scoped_df, sidebar_mask, segment_val=c6_seg, state_val=c6_state, income_val=c6_inc, age_val=c6_age)
            if not d6.empty:
                c6_cust = d6.drop_duplicates("customer_id")
                multi_rate = (c6_cust["num_products"] >= 2).mean() * 100
                active_rate = (1 - c6_cust["is_churned"].mean()) * 100

                fig6 = go.Figure()
                fig6.add_trace(
                    go.Indicator(
                        mode="gauge+number",
                        value=multi_rate,
                        number={"suffix": "%", "font": {"size": 22, "color": HDFC_NAVY}},
                        title={"text": f"<b>Multi-Product (2+)</b><br><span style='font-size:10px;color:#64748B'>{int((c6_cust['num_products']>=2).sum()):,} of {len(c6_cust):,} custs</span>", "font": {"size": 12}},
                        domain={"x": [0.02, 0.47], "y": [0.0, 0.85]},
                        gauge={
                            "axis": {"range": [0, 100], "tickwidth": 1, "tickfont": {"size": 9}},
                            "bar": {"color": HDFC_RED},
                            "bgcolor": "#EEF2F6",
                            "steps": [{"range": [0, 100], "color": "#FEE2E2"}],
                        },
                    )
                )
                fig6.add_trace(
                    go.Indicator(
                        mode="gauge+number",
                        value=active_rate,
                        number={"suffix": "%", "font": {"size": 22, "color": HDFC_NAVY}},
                        title={"text": f"<b>Active Retention</b><br><span style='font-size:10px;color:#64748B'>{int((c6_cust['is_churned']==0).sum()):,} active custs</span>", "font": {"size": 12}},
                        domain={"x": [0.53, 0.98], "y": [0.0, 0.85]},
                        gauge={
                            "axis": {"range": [0, 100], "tickwidth": 1, "tickfont": {"size": 9}},
                            "bar": {"color": HDFC_BLUE},
                            "bgcolor": "#EEF2F6",
                            "steps": [{"range": [0, 100], "color": "#DBEAFE"}],
                        },
                    )
                )
                fig6.update_layout(margin=dict(l=8, r=8, t=22, b=4))
                st.plotly_chart(compact_layout(fig6, 200), use_container_width=True)
            else:
                st.info("No data matches Gauge filters.")
            st.markdown('<div class="chart-note">Left gauge = share of customers holding 2+ products; Right gauge = share of active non-churned customers.</div>', unsafe_allow_html=True)

    with g_r2_c2:
        with st.container(border=True):
            st.markdown('<span class="chart-pill-title">7. Customer Flow: Segment → Category → Churn Outcome (Sankey)</span>', unsafe_allow_html=True)
            f7a, f7b, f7c, f7d = st.columns(4)
            c7_state = f7a.selectbox("State", ["Use sidebar", "All"] + all_states, key="c7_state")
            c7_inc = f7b.selectbox("Income", ["All"] + all_incomes, key="c7_inc")
            c7_scope = f7c.selectbox("Product scope", ["All products", "Selected product"], key="c7_scope")
            c7_flow = f7d.selectbox("Flow size by", ["Holdings Count", "Total Balance"], key="c7_flow")

            d7 = apply_chart_filters(
                scoped_df, sidebar_mask, state_val=c7_state, income_val=c7_inc,
                product_val=selected_product if c7_scope == "Selected product" else "Use sidebar"
            )
            if not d7.empty:
                val_col = "holding_id" if c7_flow == "Holdings Count" else "total_balance_inr"
                agg_fn = "count" if c7_flow == "Holdings Count" else "sum"

                segs = sorted(d7["segment"].unique())
                cats = sorted(d7["category"].unique())
                outs = ["Active", "Churned"]
                labels = segs + cats + outs
                idx = {name: i for i, name in enumerate(labels)}

                link_sc = d7.groupby(["segment", "category"], as_index=False)[val_col].agg(agg_fn)
                link_co = d7.groupby(["category", "churn_status"], as_index=False)[val_col].agg(agg_fn)

                sources = [idx[r["segment"]] for _, r in link_sc.iterrows()] + [idx[r["category"]] for _, r in link_co.iterrows()]
                targets = [idx[r["category"]] for _, r in link_sc.iterrows()] + [idx[r["churn_status"]] for _, r in link_co.iterrows()]
                values = [float(r[val_col]) for _, r in link_sc.iterrows()] + [float(r[val_col]) for _, r in link_co.iterrows()]

                node_colors = (
                    [HDFC_BLUE] * len(segs)
                    + ["#0284C7", HDFC_RED, "#F59E0B", "#6366F1"][: len(cats)]
                    + [HDFC_GREEN, HDFC_RED]
                )
                link_colors = ["rgba(0, 76, 143, 0.25)"] * len(link_sc) + [
                    "rgba(14, 159, 110, 0.30)" if r["churn_status"] == "Active" else "rgba(237, 35, 42, 0.35)"
                    for _, r in link_co.iterrows()
                ]

                fig7 = go.Figure(
                    go.Sankey(
                        node=dict(pad=12, thickness=14, label=labels, color=node_colors),
                        link=dict(source=sources, target=targets, value=values, color=link_colors),
                    )
                )
                fig7.update_layout(margin=dict(l=4, r=4, t=8, b=4))
                st.plotly_chart(compact_layout(fig7, 200), use_container_width=True)
            else:
                st.info("No data matches Sankey filters.")
            st.markdown('<div class="chart-note">Left = Customer Segment; Middle = Product Category; Right = Active vs Churned outcome.</div>', unsafe_allow_html=True)

    st.markdown(
        f'<div class="insight-footer"><b>{selected_product} Summary:</b> Held by <b>{len(sel_cust):,}</b> customers '
        f'(₹{sel_bal / 1e7:,.2f} Cr total balance exposure) with <b>{sel_ret:.1f}%</b> retention and '
        f'<b>{sel_cust["num_products"].mean() if not sel_cust.empty else 0:.2f}</b> average products per holder.</div>',
        unsafe_allow_html=True,
    )
