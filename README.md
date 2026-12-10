# Customer 360 – Churn Intelligence Platform

**Interactive Customer Analytics | SQL | Python | Machine Learning | Streamlit**

An end-to-end customer analytics and churn intelligence platform designed to identify customer churn patterns, segment customers, evaluate churn risk, and generate actionable customer retention strategies.

## 🚀 Live Dashboard

[**Launch Customer 360 – Churn Intelligence Dashboard**](https://customer-360-churn-intelligence-bi9vraxo4sugvf5tfuyssq.streamlit.app/)

## 📌 Project Overview

Customer churn directly affects business revenue, customer lifetime value, and long-term growth.

This project transforms customer data into actionable business intelligence through exploratory data analysis, SQL analytics, customer segmentation, rule-based risk scoring, and machine learning.

The platform provides an interactive dashboard for understanding customer behaviour, identifying high-risk segments, and supporting data-driven retention decisions.

## 🎯 Business Objectives

- Identify the major factors associated with customer churn.
- Analyse customer behaviour across contracts, payment methods, tenure, and service categories.
- Segment customers based on tenure and monthly spending.
- Develop a rule-based customer churn risk framework.
- Evaluate machine learning models for churn prediction.
- Translate analytical findings into actionable retention strategies.

## 🛠️ Technology Stack

| Technology | Application |
|---|---|
| Python | Data processing and analysis |
| Pandas | Data cleaning and manipulation |
| SQL | Business intelligence and analytical queries |
| Scikit-learn | Machine learning |
| Logistic Regression | Churn classification |
| Random Forest | Churn classification |
| Plotly | Interactive visualisations |
| Streamlit | Interactive dashboard |
| GitHub | Version control and project hosting |

## 📊 Dataset

- Dataset: IBM Telco Customer Churn
- Total customers: 7,043
- Original features: 21
- Final dashboard dataset: 27 columns

Data preparation included missing-value handling, duplicate validation, data type checks, and feature engineering.

## 🔍 Analytical Highlights

### 1. Customer Churn Analysis

- Total customers: 7,043
- Churned customers: 1,869
- Retained customers: 5,174
- Overall historical churn rate: 26.54%

### 2. Customer Segmentation

Customers were grouped by tenure and monthly spending.

**Tenure segmentation**

- New: 0–12 months
- Growing: 13–24 months
- Established: 25–48 months
- Loyal: 49–72 months

**Value segmentation**

- Low Value
- Medium Value
- High Value

The New + High Value customer segment showed a historical churn rate of 67.89%.

### 3. Churn Risk Intelligence

A rule-based risk scoring framework was developed using:

- Customer tenure
- Monthly charges
- Contract type
- Payment method
- Internet service

Customers were classified into Low, Medium, and High risk categories.

| Risk Level | Customers | Historical Churn Rate |
|---|---:|---:|
| Low | 3,262 | 6.38% |
| Medium | 1,860 | 28.28% |
| High | 1,921 | 59.08% |

The high-risk segment accounted for approximately 60.7% of historically churned customers.

### 4. Machine Learning

Two classification algorithms were evaluated:

- Logistic Regression
- Random Forest

**Model performance**

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Accuracy | 80.55% | 77.93% |
| Precision | 65.72% | 57.63% |
| Recall | 55.88% | 63.64% |
| F1 Score | 60.40% | 60.48% |
| ROC-AUC | 84.21% | 83.40% |

The models demonstrated different strengths. Logistic Regression achieved higher accuracy and ROC-AUC, while Random Forest achieved higher recall.

The dashboard displays exported Random Forest predictions for 1,409 held-out test customers.

**Important:** Predictions are available for the test dataset only. The remaining 5,634 customers are not presented as model-evaluated customers.

## 💼 Business Recommendations

The analysis supports several proposed retention strategies:

- Improve onboarding and engagement during the first 90 days.
- Encourage suitable longer-term contract adoption.
- Review pricing and service bundles for high-charge customers.
- Improve payment convenience.
- Prioritise personalised retention outreach for high-risk customers.
- Monitor retention campaign effectiveness using measurable business KPIs.

These are recommendations based on historical associations, not proven causal effects.

## 📈 Dashboard Features

The deployed Streamlit dashboard includes:

1. Executive Business Overview
2. Customer Churn Analysis
3. Interactive Customer Filters
4. Tenure-Based Segmentation
5. Value-Based Segmentation
6. Churn Risk Intelligence
7. Risk Score Distribution
8. Machine Learning Prediction Intelligence
9. ML Customer Explorer
10. Business Recommendations and Retention Strategy

## 🧠 Key Learning Outcomes

- End-to-end data analytics workflow
- Data cleaning and feature engineering
- SQL-based business analysis
- Exploratory data analysis
- Customer segmentation
- Rule-based risk scoring
- Classification model evaluation
- Interactive dashboard development
- Translating data insights into business recommendations

## ⚠️ Project Limitations

- The dataset represents a historical customer snapshot.
- Observed relationships do not establish causation.
- ML predictions are available for the held-out test set only.
- Model probabilities are estimates and are not guaranteed outcomes.
- Retention strategies require real-world testing before their business impact can be established.

## 👨‍💻 Project Author

Developed as an end-to-end data analytics and machine learning portfolio project.

**Project:** Customer 360 – Churn Intelligence Platform

**Live Application:** [Streamlit Dashboard](https://customer-360-churn-intelligence-bi9vraxo4sugvf5tfuyssq.streamlit.app/)
