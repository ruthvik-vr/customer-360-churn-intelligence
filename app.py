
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
# TEMPORARY RISK DIAGNOSTICS
# --------------------------------------------------

st.write("Risk Level Distribution")
st.write(df["RiskLevel"].value_counts(dropna=False))

st.write("Risk Score Statistics")
st.write(df["RiskScore"].describe())

st.write("Risk Level vs Historical Churn")

st.write(
    df.groupby("RiskLevel").agg(
        Customers=("customerID", "count"),
        Churned=("Churn", lambda x: (x == "Yes").sum())
    )
)

# DASHBOARD HEADER
st.title("📊 Customer 360 – Churn Intelligence")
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

contract_options = ["All"] + sorted(
    df["Contract"].dropna().unique().tolist()
)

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
# APPLY BUSINESS FILTERS
# --------------------------------------------------

# This dataset is used for segment analysis.
# It excludes the Customer Status filter so that
# segment churn rates remain statistically meaningful.

segment_df = df.copy()

if selected_contract != "All":
    segment_df = segment_df[
        segment_df["Contract"] == selected_contract
    ]

if selected_internet != "All":
    segment_df = segment_df[
        segment_df["InternetService"] == selected_internet
    ]

segment_df = segment_df[
    segment_df["tenure"].between(
        selected_tenure[0],
        selected_tenure[1]
    )
]

# Apply all filters for the main dashboard and explorer.

filtered_df = segment_df.copy()

if selected_status != "All":
    filtered_df = filtered_df[
        filtered_df["Churn"] == selected_status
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
# EXECUTIVE OVERVIEW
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
# STAGE 7.6: TENURE SEGMENTATION
# --------------------------------------------------

st.divider()

st.header("👥 Customer Segmentation Analysis")

st.caption(
    "Understand customer groups by relationship duration "
    "and monthly spending."
)

if len(segment_df) > 0:

    # TENURE SEGMENTATION

    st.subheader("1. Tenure-Based Segmentation")

    tenure_order = [
        "New",
        "Growing",
        "Established",
        "Loyal"
    ]

    tenure_data = (
        segment_df.groupby("TenureSegment")
        .agg(
            Customers=("customerID", "count"),
            Churned=("Churn", lambda x: (x == "Yes").sum()),
            Average_Monthly_Charges=("MonthlyCharges", "mean"),
            Average_Tenure=("tenure", "mean")
        )
        .reset_index()
    )

    tenure_data["Churn Rate"] = (
        tenure_data["Churned"] /
        tenure_data["Customers"] * 100
    )

    tenure_data["TenureSegment"] = pd.Categorical(
        tenure_data["TenureSegment"],
        categories=tenure_order,
        ordered=True
    )

    tenure_data = tenure_data.sort_values("TenureSegment")

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            tenure_data,
            x="TenureSegment",
            y="Customers",
            color="TenureSegment",
            text="Customers",
            title="Customer Count by Tenure Segment"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        fig = px.bar(
            tenure_data,
            x="TenureSegment",
            y="Churn Rate",
            color="TenureSegment",
            text="Churn Rate",
            title="Historical Churn Rate by Tenure"
        )

        fig.update_traces(
            texttemplate="%{text:.1f}%"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.dataframe(
        tenure_data,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------------------
    # VALUE SEGMENTATION
    # --------------------------------------------------

    st.divider()

    st.subheader("2. Customer Value Segmentation")

    value_order = [
        "Low Value",
        "Medium Value",
        "High Value"
    ]

    value_data = (
        segment_df.groupby("ValueSegment")
        .agg(
            Customers=("customerID", "count"),
            Churned=("Churn", lambda x: (x == "Yes").sum()),
            Average_Monthly_Charges=("MonthlyCharges", "mean"),
            Average_Total_Charges=("TotalCharges", "mean")
        )
        .reset_index()
    )

    value_data["Churn Rate"] = (
        value_data["Churned"] /
        value_data["Customers"] * 100
    )

    value_data["ValueSegment"] = pd.Categorical(
        value_data["ValueSegment"],
        categories=value_order,
        ordered=True
    )

    value_data = value_data.sort_values("ValueSegment")

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            value_data,
            x="ValueSegment",
            y="Customers",
            color="ValueSegment",
            text="Customers",
            title="Customer Count by Value Segment"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        fig = px.bar(
            value_data,
            x="ValueSegment",
            y="Churn Rate",
            color="ValueSegment",
            text="Churn Rate",
            title="Historical Churn Rate by Customer Value"
        )

        fig.update_traces(
            texttemplate="%{text:.1f}%"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.dataframe(
        value_data,
        use_container_width=True,
        hide_index=True
    )

  
    # --------------------------------------------------
    # SEGMENT PERFORMANCE COMPARISON
    # --------------------------------------------------

    st.divider()

    st.subheader("3. Segment Performance Comparison")

    tenure_comparison = tenure_data[
        ["TenureSegment", "Customers", "Churned", "Churn Rate"]
    ].copy()

    tenure_comparison["Segment Type"] = "Tenure"

    tenure_comparison = tenure_comparison.rename(
        columns={"TenureSegment": "Segment"}
    )

    value_comparison = value_data[
        ["ValueSegment", "Customers", "Churned", "Churn Rate"]
    ].copy()

    value_comparison["Segment Type"] = "Customer Value"

    value_comparison = value_comparison.rename(
        columns={"ValueSegment": "Segment"}
    )

    comparison_data = pd.concat(
        [tenure_comparison, value_comparison],
        ignore_index=True
    )

    comparison_data["Segment"] = (
        comparison_data["Segment"].astype(str)
    )

    fig = px.bar(
        comparison_data,
        x="Segment",
        y="Churn Rate",
        color="Segment Type",
        barmode="group",
        text="Churn Rate",
        title="Historical Churn Rate: Tenure vs Customer Value"
    )

    fig.update_traces(
        texttemplate="%{text:.1f}%"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.dataframe(
        comparison_data,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Segment churn rates respect Contract, Internet Service "
        "and Tenure filters, but intentionally ignore the "
        "Customer Status filter."
    )

else:
    st.warning(
        "No customers available for segmentation with the selected filters."
    )

# --------------------------------------------------
# CUSTOMER DATA EXPLORER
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
