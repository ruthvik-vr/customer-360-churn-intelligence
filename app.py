
import streamlit as st
import pandas as pd
import plotly.express as px

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Customer 360 | Churn Intelligence",
    page_icon="📊",
    layout="wide"
)

# LOAD CUSTOMER DATA
@st.cache_data
def load_data():
    return pd.read_csv("customer_360_dashboard_data.csv")

df = load_data()

# DASHBOARD HEADER
st.title("📊 Customer 360 – Churn Intelligence")
st.caption("Interactive Customer Analytics and Machine Learning Dashboard")

st.divider()

# KEY PERFORMANCE INDICATORS
total_customers = len(df)
churned_customers = (df["Churn"] == "Yes").sum()
retained_customers = (df["Churn"] == "No").sum()

churn_rate = churned_customers / total_customers * 100
avg_monthly_charges = df["MonthlyCharges"].mean()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Customers", f"{total_customers:,}")
col2.metric("Churned Customers", f"{churned_customers:,}")
col3.metric("Historical Churn Rate", f"{churn_rate:.2f}%")
col4.metric("Average Monthly Charges", f"${avg_monthly_charges:.2f}")

st.divider()

# CUSTOMER OVERVIEW
st.subheader("Customer Overview")

left, right = st.columns(2)

with left:
    churn_counts = (
        df["Churn"]
        .value_counts()
        .rename_axis("Customer Status")
        .reset_index(name="Customers")
    )

    fig = px.pie(
        churn_counts,
        names="Customer Status",
        values="Customers",
        title="Customer Retention vs Churn",
        hole=0.45
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    contract_data = (
        df.groupby("Contract")
        .agg(
            Customers=("customerID", "count"),
            Churned=("Churn", lambda x: (x == "Yes").sum())
        )
        .reset_index()
    )

    contract_data["Churn Rate"] = (
        contract_data["Churned"] /
        contract_data["Customers"] * 100
    )

    fig = px.bar(
        contract_data,
        x="Contract",
        y="Churn Rate",
        color="Contract",
        text="Churn Rate",
        title="Historical Churn Rate by Contract"
    )

    fig.update_traces(texttemplate="%{text:.1f}%")
    st.plotly_chart(fig, use_container_width=True)

# CUSTOMER DATA PREVIEW
st.subheader("Customer Data Preview")

st.dataframe(
    df.head(20),
    use_container_width=True
)

st.caption("Customer 360 Churn Intelligence | Portfolio Project")
