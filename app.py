
import streamlit as st
import pandas as pd
import plotly.express as px

# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Customer 360 | Churn Intelligence",
    page_icon="📊",
    layout="wide"
)

# ==================================================
# 2. LOAD DATA
# ==================================================

@st.cache_data
def load_data():
    return pd.read_csv("customer_360_dashboard_data.csv")

df = load_data()

# ==================================================
# 3. DASHBOARD HEADER
# ==================================================

st.title("📊 Customer 360 – Churn Intelligence")

st.caption(
    "Interactive Customer Analytics, Segmentation "
    "and Machine Learning Intelligence Platform"
)

st.divider()

# ==================================================
# 4. SIDEBAR FILTERS
# ==================================================

st.sidebar.title("🎯 Customer Filters")

st.sidebar.caption(
    "Filter customers to explore business performance."
)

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

# ==================================================
# 5. APPLY FILTERS
# ==================================================

# segment_df excludes Customer Status intentionally.
# This ensures historical churn rates remain meaningful.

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

# filtered_df applies all four filters.

filtered_df = segment_df.copy()

if selected_status != "All":
    filtered_df = filtered_df[
        filtered_df["Churn"] == selected_status
    ]

# ==================================================
# 6. EXECUTIVE OVERVIEW
# ==================================================

st.subheader("Executive Overview")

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

# ==================================================
# 7. CUSTOMER CHURN ANALYSIS
# ==================================================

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
            .map({
                "Yes": "Churned",
                "No": "Retained"
            })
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
                Churned=(
                    "Churn",
                    lambda x: (x == "Yes").sum()
                )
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
    st.warning(
        "No customers match the selected filters."
    )

# ==================================================
# 8. STAGE 7.6 – CUSTOMER SEGMENTATION
# ==================================================

st.divider()

st.header("👥 Customer Segmentation Analysis")

st.caption(
    "Understand customer groups by relationship duration "
    "and monthly spending."
)

if len(segment_df) > 0:

    # ----------------------------------------------
    # 8A. TENURE SEGMENTATION
    # ----------------------------------------------

    st.subheader("1. Tenure-Based Segmentation")

    tenure_order = [
        "New",
        "Growing",
        "Established",
        "Loyal"
    ]

    tenure_data = (
        segment_df.groupby(
            "TenureSegment",
            observed=True
        )
        .agg(
            Customers=("customerID", "count"),
            Churned=(
                "Churn",
                lambda x: (x == "Yes").sum()
            ),
            Average_Monthly_Charges=(
                "MonthlyCharges", "mean"
            ),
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

    tenure_data = tenure_data.sort_values(
        "TenureSegment"
    )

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

    # ----------------------------------------------
    # 8B. VALUE SEGMENTATION
    # ----------------------------------------------

    st.divider()

    st.subheader("2. Customer Value Segmentation")

    value_order = [
        "Low Value",
        "Medium Value",
        "High Value"
    ]

    value_data = (
        segment_df.groupby(
            "ValueSegment",
            observed=True
        )
        .agg(
            Customers=("customerID", "count"),
            Churned=(
                "Churn",
                lambda x: (x == "Yes").sum()
            ),
            Average_Monthly_Charges=(
                "MonthlyCharges", "mean"
            ),
            Average_Total_Charges=(
                "TotalCharges", "mean"
            )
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

    value_data = value_data.sort_values(
        "ValueSegment"
    )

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

    # ----------------------------------------------
    # 8C. SEGMENT PERFORMANCE COMPARISON
    # ----------------------------------------------

    st.divider()

    st.subheader("3. Segment Performance Comparison")

    tenure_comparison = tenure_data[
        [
            "TenureSegment",
            "Customers",
            "Churned",
            "Churn Rate"
        ]
    ].copy()

    tenure_comparison["Segment Type"] = "Tenure"

    tenure_comparison = tenure_comparison.rename(
        columns={
            "TenureSegment": "Segment"
        }
    )

    value_comparison = value_data[
        [
            "ValueSegment",
            "Customers",
            "Churned",
            "Churn Rate"
        ]
    ].copy()

    value_comparison["Segment Type"] = "Customer Value"

    value_comparison = value_comparison.rename(
        columns={
            "ValueSegment": "Segment"
        }
    )

    comparison_data = pd.concat(
        [
            tenure_comparison,
            value_comparison
        ],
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
        "No customers available for segmentation "
        "with the selected filters."
    )

# ==================================================
# 9. STAGE 7.7 – CHURN RISK INTELLIGENCE
# ==================================================

st.divider()

st.header("🚨 Churn Risk Intelligence")

st.caption(
    "Identify customer groups with elevated historical churn "
    "using the rule-based customer risk score."
)

# Use segment_df to prevent Customer Status
# filtering from distorting historical churn rates.

risk_df = segment_df.copy()

if len(risk_df) > 0:

    risk_order = [
        "Low",
        "Medium",
        "High"
    ]

    # ----------------------------------------------
    # 9A. RISK SUMMARY
    # ----------------------------------------------

    risk_summary = (
        risk_df.groupby(
            "RiskLevel",
            observed=True
        )
        .agg(
            Customers=("customerID", "count"),
            Churned=(
                "Churn",
                lambda x: (x == "Yes").sum()
            ),
            Average_Risk_Score=(
                "RiskScore", "mean"
            )
        )
        .reset_index()
    )

    risk_summary["Churn Rate"] = (
        risk_summary["Churned"] /
        risk_summary["Customers"] * 100
    )

    risk_summary["RiskLevel"] = pd.Categorical(
        risk_summary["RiskLevel"],
        categories=risk_order,
        ordered=True
    )

    risk_summary = risk_summary.sort_values(
        "RiskLevel"
    )

    # ----------------------------------------------
    # 9B. RISK KPI CARDS
    # ----------------------------------------------

    high_risk = risk_df[
        risk_df["RiskLevel"] == "High"
    ]

    medium_risk = risk_df[
        risk_df["RiskLevel"] == "Medium"
    ]

    low_risk = risk_df[
        risk_df["RiskLevel"] == "Low"
    ]

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "High-Risk Customers",
        f"{len(high_risk):,}"
    )

    c2.metric(
        "Medium-Risk Customers",
        f"{len(medium_risk):,}"
    )

    c3.metric(
        "Low-Risk Customers",
        f"{len(low_risk):,}"
    )

    # ----------------------------------------------
    # 9C. RISK DISTRIBUTION
    # ----------------------------------------------

    st.divider()

    st.subheader("1. Customer Risk Distribution")

    left, right = st.columns(2)

    with left:

        fig = px.pie(
            risk_summary,
            names="RiskLevel",
            values="Customers",
            title="Customer Distribution by Risk Level",
            hole=0.45
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        fig = px.bar(
            risk_summary,
            x="RiskLevel",
            y="Customers",
            color="RiskLevel",
            text="Customers",
            title="Number of Customers by Risk Level"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # ----------------------------------------------
    # 9D. HISTORICAL CHURN BY RISK
    # ----------------------------------------------

    st.divider()

    st.subheader("2. Historical Churn by Risk Level")

    fig = px.bar(
        risk_summary,
        x="RiskLevel",
        y="Churn Rate",
        color="RiskLevel",
        text="Churn Rate",
        title="Historical Churn Rate Across Risk Categories"
    )

    fig.update_traces(
        texttemplate="%{text:.1f}%"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.dataframe(
        risk_summary,
        use_container_width=True,
        hide_index=True
    )

    # ----------------------------------------------
    # 9E. RISK SCORE DISTRIBUTION
    # ----------------------------------------------

    st.divider()

    st.subheader("3. Risk Score Analysis")

    fig = px.histogram(
        risk_df,
        x="RiskScore",
        color="RiskLevel",
        barmode="group",
        title="Customer Distribution Across Risk Scores",
        labels={
            "RiskScore": "Rule-Based Risk Score",
            "count": "Number of Customers"
        }
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # ----------------------------------------------
    # 9F. CUSTOMER RISK EXPLORER
    # ----------------------------------------------

    st.divider()

    st.subheader("4. Customer Risk Explorer")

    selected_risk = st.selectbox(
        "Select Risk Category",
        [
            "All Risk Levels",
            "High",
            "Medium",
            "Low"
        ],
        key="risk_explorer_filter"
    )

    risk_customers = risk_df.copy()

    if selected_risk != "All Risk Levels":

        risk_customers = risk_customers[
            risk_customers["RiskLevel"] == selected_risk
        ]

    risk_customers = risk_customers.sort_values(
        by="RiskScore",
        ascending=False
    )

    display_columns = [
        "customerID",
        "tenure",
        "Contract",
        "MonthlyCharges",
        "RiskScore",
        "RiskLevel",
        "Churn"
    ]

    st.write(
        f"Customers displayed: {len(risk_customers):,}"
    )

    st.dataframe(
        risk_customers[display_columns].head(100),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Risk scores are rule-based historical indicators. "
        "They are not guaranteed predictions of future churn."
    )

else:

    st.warning(
        "No customers available for risk analysis "
        "under the selected filters."
    )
# --------------------------------------------------
# STAGE 7.8 - MACHINE LEARNING PREDICTION INTELLIGENCE
# --------------------------------------------------

st.header("🤖 Machine Learning Prediction Intelligence")

st.write(
    "Machine learning predictions generated using the "
    "Random Forest model on the held-out test dataset."
)

# Keep only customers with actual ML evaluations
ml_df = filtered_df[
    filtered_df["ML_Predicted_Churn"] != "Not Evaluated"
].copy()

# Remove missing probability values
ml_df = ml_df.dropna(subset=["ML_Churn_Probability"])

if len(ml_df) > 0:

    # --------------------------------------------------
    # ML PREDICTION KPIs
    # --------------------------------------------------

    total_evaluated = len(ml_df)

    predicted_churn = (
        ml_df["ML_Predicted_Churn"] == "Churn"
    ).sum()

    predicted_retained = (
        ml_df["ML_Predicted_Churn"] == "Retained"
    ).sum()

    avg_probability = ml_df["ML_Churn_Probability"].mean()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("ML Evaluated Customers", f"{total_evaluated:,}")
    col2.metric("Predicted Churn", f"{predicted_churn:,}")
    col3.metric("Predicted Retained", f"{predicted_retained:,}")
    col4.metric("Average Churn Probability", f"{avg_probability:.1%}")

    st.divider()

    # --------------------------------------------------
    # PREDICTION DISTRIBUTION
    # --------------------------------------------------

    st.subheader("Machine Learning Prediction Distribution")

    prediction_counts = (
        ml_df["ML_Predicted_Churn"]
        .value_counts()
        .reset_index()
    )

    prediction_counts.columns = ["Prediction", "Customers"]

    col1, col2 = st.columns(2)

    with col1:
        fig = px.pie(
            prediction_counts,
            names="Prediction",
            values="Customers",
            title="Predicted Churn vs Retained",
            hole=0.45
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.bar(
            prediction_counts,
            x="Prediction",
            y="Customers",
            title="Customer Prediction Counts",
            text="Customers"
        )

        st.plotly_chart(fig, use_container_width=True)

    # --------------------------------------------------
    # CHURN PROBABILITY DISTRIBUTION
    # --------------------------------------------------

    st.subheader("Churn Probability Analysis")

    fig = px.histogram(
        ml_df,
        x="ML_Churn_Probability",
        nbins=20,
        title="Distribution of Predicted Churn Probabilities",
        labels={
            "ML_Churn_Probability": "Predicted Churn Probability"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

    # --------------------------------------------------
    # ML CUSTOMER EXPLORER
    # --------------------------------------------------

    st.subheader("Machine Learning Customer Explorer")

    prediction_filter = st.selectbox(
        "Select ML Prediction",
        ["All", "Churn", "Retained"],
        key="ml_prediction_filter"
    )

    ml_explorer = ml_df.copy()

    if prediction_filter != "All":
        ml_explorer = ml_explorer[
            ml_explorer["ML_Predicted_Churn"] == prediction_filter
        ]

    ml_explorer = ml_explorer.sort_values(
        "ML_Churn_Probability",
        ascending=False
    )

    st.dataframe(
        ml_explorer[
            [
                "customerID",
                "tenure",
                "Contract",
                "MonthlyCharges",
                "RiskLevel",
                "RiskScore",
                "ML_Predicted_Churn",
                "ML_Churn_Probability"
            ]
        ].head(100),
        use_container_width=True
    )

    st.caption(
        "Predictions are available only for evaluated test customers. "
        "Churn probabilities are model estimates, not guarantees."
    )

else:
    st.info(
        "No ML-evaluated customers match the current dashboard filters. "
        "Change your filters to view predictions."
    )

# --------------------------------------------------
# STAGE 7.9 - BUSINESS RECOMMENDATIONS
# --------------------------------------------------

st.header("💼 Business Recommendations & Retention Strategy")

st.write(
    "Actionable recommendations derived from customer churn, "
    "segmentation, risk scoring and machine learning analysis."
)

# --------------------------------------------------
# KEY BUSINESS FINDINGS
# --------------------------------------------------

st.subheader("1. Key Business Findings")

col1, col2, col3 = st.columns(3)

col1.metric("Overall Historical Churn", "26.54%")
col2.metric("High-Risk Customer Churn", "59.08%")
col3.metric("New + High Value Segment Churn", "67.89%")

st.markdown("""
- Month-to-month customers show substantially higher churn than customers
  on longer contracts.
- New customers have higher historical churn than long-tenure customers.
- High monthly charges are associated with higher churn.
- Electronic check users and fiber-optic customers show elevated churn.
- The high-risk group contains approximately 60.7% of historically churned customers.
""")

st.divider()

# --------------------------------------------------
# RETENTION STRATEGIES
# --------------------------------------------------

st.subheader("2. Recommended Retention Strategies")

recommendations = pd.DataFrame({
    "Customer Segment": [
        "New Customers",
        "Month-to-Month Customers",
        "High Monthly Charge Customers",
        "Electronic Check Users",
        "High-Risk Customers"
    ],
    "Business Problem": [
        "High early-stage churn",
        "Lower contract commitment",
        "Higher churn association",
        "Higher historical churn",
        "Elevated overall churn risk"
    ],
    "Recommended Action": [
        "Introduce a 90-day onboarding and engagement program.",
        "Offer suitable annual-plan incentives.",
        "Review plan value and offer relevant bundles.",
        "Encourage convenient automatic payment options.",
        "Prioritize personalized retention outreach."
    ],
    "Success Metric": [
        "90-day retention rate",
        "Contract conversion rate",
        "Segment churn rate",
        "Payment-method adoption",
        "High-risk customer retention"
    ]
})

st.dataframe(
    recommendations,
    use_container_width=True,
    hide_index=True
)

st.divider()

# --------------------------------------------------
# SEGMENT-BASED STRATEGY
# --------------------------------------------------

st.subheader("3. Customer Lifecycle Retention Strategy")

lifecycle_strategy = pd.DataFrame({
    "Tenure Segment": [
        "New",
        "Growing",
        "Established",
        "Loyal"
    ],
    "Business Priority": [
        "Very High",
        "High",
        "Medium",
        "Retention & Loyalty"
    ],
    "Recommended Strategy": [
        "Improve onboarding, support and early engagement.",
        "Use proactive service check-ins and relevant offers.",
        "Identify service issues and strengthen satisfaction.",
        "Reward loyalty and introduce referral benefits."
    ]
})

st.dataframe(
    lifecycle_strategy,
    use_container_width=True,
    hide_index=True
)

st.divider()

# --------------------------------------------------
# BUSINESS IMPACT FRAMEWORK
# --------------------------------------------------

st.subheader("4. Retention Performance Measurement")

st.markdown("""
Track the following business KPIs after implementing retention campaigns:

1. Monthly customer churn rate.
2. Customer retention rate.
3. High-risk customer retention rate.
4. Month-to-month to annual contract conversion.
5. Average revenue per customer.
6. Customer lifetime value.
7. Retention campaign success rate.

**Measurement recommendation:** Compare campaign participants with a suitable
control group before attributing any churn reduction to a retention campaign.
""")

st.caption(
    "Recommendations are based on historical associations in the dataset. "
    "They are proposed business actions, not proven causal effects."
)
# ==================================================
# 10. CUSTOMER DATA EXPLORER
# ==================================================

st.divider()

st.subheader("Customer Data Explorer")

st.dataframe(
    filtered_df.head(100),
    use_container_width=True
)

st.caption(
    "Customer 360 | Interactive Churn Intelligence"
)
