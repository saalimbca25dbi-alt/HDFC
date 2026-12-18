
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="HDFC Credit Risk Dashboard",
    page_icon="🏦",
    layout="wide"
)

# ---------------- LOAD DATA ----------------
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"

@st.cache_data
def load_data():
    loans = pd.read_csv(DATA_DIR / "loans.csv")
    customers = pd.read_csv(DATA_DIR / "customers.csv")

    loans["disbursal_date"] = pd.to_datetime(
        loans["disbursal_date"], errors="coerce"
    )

    data = loans.merge(customers, on="customer_id", how="left")
    data["default_status"] = data["default_flag"].map(
        {0: "Non-Default", 1: "Default"}
    )
    return data

try:
    df = load_data()
except Exception as e:
    st.error(f"Data loading error: {e}")
    st.info("Check that data/loans.csv and data/customers.csv exist.")
    st.stop()

# ---------------- TITLE ----------------
st.title("🏦 HDFC Retail Banking – Credit Risk Dashboard")
st.caption("Loan portfolio analysis | Default risk | Customer insights")
st.divider()

# ---------------- SIDEBAR FILTERS ----------------
st.sidebar.header("Global Filters")

states = sorted(df["state"].dropna().unique())
segments = sorted(df["segment"].dropna().unique())
loan_types = sorted(df["loan_type"].dropna().unique())
age_bands = sorted(df["age_band"].dropna().unique())
income_bands = sorted(df["income_band"].dropna().unique())

selected_states = st.sidebar.multiselect(
    "Select State", states, default=states
)
selected_segments = st.sidebar.multiselect(
    "Select Customer Segment", segments, default=segments
)
selected_loans = st.sidebar.multiselect(
    "Select Loan Type", loan_types, default=loan_types
)
selected_ages = st.sidebar.multiselect(
    "Select Age Band", age_bands, default=age_bands
)
selected_income = st.sidebar.multiselect(
    "Select Income Band", income_bands, default=income_bands
)

filtered = df[
    df["state"].isin(selected_states)
    & df["segment"].isin(selected_segments)
    & df["loan_type"].isin(selected_loans)
    & df["age_band"].isin(selected_ages)
    & df["income_band"].isin(selected_income)
].copy()

if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# ---------------- KPI SECTION ----------------
total_loans = len(filtered)
total_defaults = int(filtered["default_flag"].sum())
default_rate = (
    total_defaults / total_loans * 100 if total_loans else 0
)
total_exposure = filtered["principal_inr"].sum()
high_risk = int((filtered["delinquency_count"] >= 2).sum())

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Loans", f"{total_loans:,}")
c2.metric("Default Loans", f"{total_defaults:,}")
c3.metric("Default Rate", f"{default_rate:.2f}%")
c4.metric("Loan Exposure", f"₹{total_exposure:,.0f}")
c5.metric("High Risk Loans", f"{high_risk:,}")

st.divider()

# ---------------- CHART 1 ----------------
st.subheader("1. Loan Distribution by Loan Type")

loan_chart_data = filtered.copy()
loan_chart_types = st.multiselect(
    "Chart 1 – Choose loan types",
    sorted(loan_chart_data["loan_type"].dropna().unique()),
    default=sorted(loan_chart_data["loan_type"].dropna().unique()),
    key="chart1"
)
loan_chart_data = loan_chart_data[
    loan_chart_data["loan_type"].isin(loan_chart_types)
]

if not loan_chart_data.empty:
    chart1 = loan_chart_data.groupby("loan_type", as_index=False)[
        "principal_inr"
    ].sum()

    fig1 = px.bar(
        chart1,
        x="loan_type",
        y="principal_inr",
        color="loan_type",
        title="Total Loan Amount by Loan Type",
        labels={
            "loan_type": "Loan Type",
            "principal_inr": "Loan Amount (₹)"
        }
    )
    st.plotly_chart(fig1, use_container_width=True)

# ---------------- CHART 2 ----------------
st.subheader("2. Default vs Non-Default Loans")

status_options = ["Default", "Non-Default"]
selected_status = st.multiselect(
    "Chart 2 – Select loan status",
    status_options,
    default=status_options,
    key="chart2"
)

status_data = filtered[
    filtered["default_status"].isin(selected_status)
]
status_count = status_data["default_status"].value_counts().reset_index()
status_count.columns = ["Status", "Count"]

if not status_count.empty:
    fig2 = px.pie(
        status_count,
        names="Status",
        values="Count",
        hole=0.45,
        title="Loan Default Status"
    )
    st.plotly_chart(fig2, use_container_width=True)

# ---------------- CHART 3 ----------------
st.subheader("3. Default Rate by Loan Type")

chart3_types = st.multiselect(
    "Chart 3 – Choose loan types",
    sorted(filtered["loan_type"].dropna().unique()),
    default=sorted(filtered["loan_type"].dropna().unique()),
    key="chart3"
)

data3 = filtered[filtered["loan_type"].isin(chart3_types)]

if not data3.empty:
    default_by_type = (
        data3.groupby("loan_type")["default_flag"]
        .mean()
        .mul(100)
        .reset_index(name="default_rate")
    )

    fig3 = px.bar(
        default_by_type,
        x="loan_type",
        y="default_rate",
        color="default_rate",
        title="Default Rate by Loan Type (%)",
        labels={
            "loan_type": "Loan Type",
            "default_rate": "Default Rate (%)"
        }
    )
    st.plotly_chart(fig3, use_container_width=True)

# ---------------- CHART 4 ----------------
st.subheader("4. Delinquency Analysis")

min_delinquency = int(filtered["delinquency_count"].min())
max_delinquency = int(filtered["delinquency_count"].max())

selected_delinquency = st.slider(
    "Chart 4 – Maximum delinquency count",
    min_value=min_delinquency,
    max_value=max_delinquency,
    value=max_delinquency,
    key="chart4"
)

data4 = filtered[
    filtered["delinquency_count"] <= selected_delinquency
]

delinquency_data = (
    data4.groupby("delinquency_count")
    .size()
    .reset_index(name="Number of Loans")
)

fig4 = px.bar(
    delinquency_data,
    x="delinquency_count",
    y="Number of Loans",
    title="Loans by Delinquency Count",
    labels={
        "delinquency_count": "Delinquency Count",
        "Number of Loans": "Number of Loans"
    }
)
st.plotly_chart(fig4, use_container_width=True)

# ---------------- CHART 5 ----------------
st.subheader("5. Credit Risk by Customer Age Band")

age_options = sorted(filtered["age_band"].dropna().unique())
selected_age_chart = st.multiselect(
    "Chart 5 – Choose age bands",
    age_options,
    default=age_options,
    key="chart5"
)

data5 = filtered[filtered["age_band"].isin(selected_age_chart)]

if not data5.empty:
    age_risk = (
        data5.groupby("age_band")["default_flag"]
        .mean()
        .mul(100)
        .reset_index(name="default_rate")
    )

    fig5 = px.bar(
        age_risk,
        x="age_band",
        y="default_rate",
        color="default_rate",
        title="Default Rate by Customer Age Band",
        labels={
            "age_band": "Age Band",
            "default_rate": "Default Rate (%)"
        }
    )
    st.plotly_chart(fig5, use_container_width=True)

# ---------------- CHART 6 ----------------
st.subheader("6. Loan Principal vs Interest Rate")

interest_min = float(filtered["interest_rate"].min())
interest_max = float(filtered["interest_rate"].max())

interest_range = st.slider(
    "Chart 6 – Select interest rate range (%)",
    min_value=interest_min,
    max_value=interest_max,
    value=(interest_min, interest_max),
    key="chart6"
)

data6 = filtered[
    filtered["interest_rate"].between(
        interest_range[0], interest_range[1]
    )
]

fig6 = px.scatter(
    data6,
    x="principal_inr",
    y="interest_rate",
    color="default_status",
    hover_data=["loan_type", "tenure_months", "delinquency_count"],
    title="Loan Amount vs Interest Rate",
    labels={
        "principal_inr": "Loan Principal (₹)",
        "interest_rate": "Interest Rate (%)"
    }
)
st.plotly_chart(fig6, use_container_width=True)

# ---------------- CHART 7 ----------------
st.subheader("7. State-wise Default Risk")

state_options = sorted(filtered["state"].dropna().unique())
selected_states_chart = st.multiselect(
    "Chart 7 – Choose states",
    state_options,
    default=state_options,
    key="chart7"
)

data7 = filtered[filtered["state"].isin(selected_states_chart)]

if not data7.empty:
    state_risk = (
        data7.groupby("state")["default_flag"]
        .mean()
        .mul(100)
        .reset_index(name="default_rate")
    )

    fig7 = px.bar(
        state_risk,
        x="state",
        y="default_rate",
        color="default_rate",
        title="State-wise Default Rate (%)",
        labels={
            "state": "State",
            "default_rate": "Default Rate (%)"
        }
    )
    st.plotly_chart(fig7, use_container_width=True)

# ---------------- WATCHLIST ----------------
st.divider()
st.subheader("⚠️ High Risk Loan Watchlist")

watchlist = filtered[
    (filtered["default_flag"] == 1)
    | (filtered["delinquency_count"] >= 2)
].copy()

columns_to_show = [
    "loan_id",
    "customer_id",
    "loan_type",
    "principal_inr",
    "interest_rate",
    "delinquency_count",
    "default_status",
    "state"
]

st.dataframe(
    watchlist[columns_to_show].sort_values(
        "delinquency_count", ascending=False
    ),
    use_container_width=True
)

csv_data = watchlist[columns_to_show].to_csv(index=False).encode("utf-8")

st.download_button(
    "Download High Risk Loans CSV",
    data=csv_data,
    file_name="hdfc_high_risk_loans.csv",
    mime="text/csv"
)

st.caption(
    "Note: This dashboard uses the project's provided sample dataset "
    "for educational analysis. It is not live HDFC customer data."
)
