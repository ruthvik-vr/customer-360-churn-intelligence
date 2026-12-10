
import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Customer 360 | Churn Intelligence",
    page_icon="📊",
    layout="wide"
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():
    return pd.read_csv("customer_360_dashboard_data.csv")

df = load_data()

# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.title("📊 Customer 360 – Churn Intelligence")
st.caption("Interactive Customer Analytics and Churn Intelligence Platform")

st.divider()

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.title("🎯 Customer Filters")

st.sidebar.caption("Filter customers to explore business performance.")

contract_options = ["All"] + sorted(df["Contract"].dropna().unique().tolist())

selected_contract = st.sidebar.selectbox(
    "Contract Type",
    contract_options
)

internet_options = ["All"] + sorted(
    df["InternetService"].dropna().unique().tolist()
)

selected_internet = st.sidebar.selectbox(
    "Internet Service",
    internet_options
)

status_options = ["All", "Yes", "No"]

selected_status = st.sidebar.selectbox(
    "Customer Status",
    status_options,
    format_func=lambda x: {
        "All": "All Customers",
        "Yes": "Churned",
        "No": "Retained"
    }[x]
)

min_tenure = int(df["tenure"].min())
max_tenure = int(df["tenure"].max())

selected_tenure = st.sidebar.slider(
    "Customer Tenure (Months)",
    min_value=min_tenure,
    max_value=max_tenure,
    value=(min_tenure, max_tenure)
)

# --------------------------------------------------
# APPLY FILTERS
# --------------------------------------------------

filtered_df = df.copy()

if selected_contract != "All":
    filtered_df = filtered_df[
        filtered_df["Contract"] == selected_contract
    ]

if selected_internet != "All":
    filtered_df = filtered_df[
        filtered_df["InternetService"] == selected_internet
    ]

if selected_status != "All":
    filtered_df = filtered_df[
        filtered_df["Churn"] == selected_status
    ]

filtered_df = filtered_df[
    filtered_df["tenure"].between(
        selected_tenure[0],
        selected_tenure[1]
    )
]

# --------------------------------------------------
# FILTERED KPI CALCULATIONS
# --------------------------------------------------

total_customers = len(filtered_df)

churned_customers = (
    filtered_df["Churn"] == "Yes"
).sum()

retained_customers = (
    filtered_df["Churn"] == "No"
).sum()

churn_rate = (
    churned_customers / total_customers * 100
    if total_customers > 0 else 0
)

avg_monthly_charges = (
    filtered_df["MonthlyCharges"].mean()
    if total_customers > 0 else 0
)

# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

st.subheader("Executive Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Filtered Customers",
    f"{total_customers:,}"
)

col2.metric(
    "Churned Customers",
    f"{churned_customers:,}"
)

col3.metric(
    "Historical Churn Rate",
    f"{churn_rate:.2f}%"
)

col4.metric(
    "Average Monthly Charges",
    f"${avg_monthly_charges:.2f}"
)

st.caption(
    f"Showing {total_customers:,} of {len(df):,} total customers."
)

st.divider()

# --------------------------------------------------
# CHURN DISTRIBUTION
# --------------------------------------------------

st.subheader("Customer Churn Analysis")

if total_customers > 0:

    left, right = st.columns(2)

    with left:

        churn_counts = (
            filtered_df["Churn"]
            .value_counts()
            .rename_axis("Customer Status")
            .reset_index(name="Customers")
        )

        churn_counts["Customer Status"] = (
            churn_counts["Customer Status"]
            .map({"Yes": "Churned", "No": "Retained"})
        )

        fig = px.pie(
            churn_counts,
            names="Customer Status",
            values="Customers",
            title="Customer Retention vs Churn",
            hole=0.45
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # --------------------------------------------------
    # CONTRACT ANALYSIS
    # --------------------------------------------------

    with right:

        contract_data = (
            filtered_df.groupby("Contract")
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
            title="Churn Rate by Contract Type"
        )

        fig.update_traces(
            texttemplate="%{text:.1f}%"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

else:
    st.warning("No customers match the selected filters.")

# --------------------------------------------------
# CUSTOMER DATA PREVIEW
# --------------------------------------------------

st.divider()

st.subheader("Customer Data Explorer")

st.dataframe(
    filtered_df.head(100),
    use_container_width=True
)

st.caption(
    "Customer 360 | Interactive Churn Intelligence"
)
