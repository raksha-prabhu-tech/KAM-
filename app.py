import streamlit as st
import pandas as pd
import numpy as np

# --------------------------
# Page Config
# --------------------------
st.set_page_config(
    page_title="AI-Powered KAM Platform",
    layout="wide"
)

st.title("AI-Powered Key Account Management (KAM) Platform")

st.markdown(
    """
    This is a prototype AI-driven KAM platform built for a generic B2B company.  
    It uses an enriched KAM dataset with health scores, churn risk, upsell potential, and clusters.
    """
)

# --------------------------
# File Upload
# --------------------------
st.sidebar.header("Upload KAM Dataset")

uploaded_file = st.sidebar.file_uploader(
    "Upload the Excel file (KAM_Analytics_Complete_FINAL.xlsx)",
    type=["xlsx"]
)

if uploaded_file is None:
    st.info("Please upload the Excel file to view the dashboard.")
    st.stop()

# Read the main dataset sheet
try:
    xls = pd.ExcelFile(uploaded_file)
    df = pd.read_excel(xls, sheet_name="Full_Dataset")
except Exception as e:
    st.error("Could not read 'Full_Dataset' sheet from the file. Please check the file structure.")
    st.stop()

# --------------------------
# Basic Cleaning / Types
# --------------------------
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

# Ensure some columns exist
required_cols = [
    "Account_ID", "Industry", "Monthly_Revenue", "Usage_Rate", "Tickets_30D",
    "Resolution_Time_hrs", "Sentiment_Score", "Engagement_Score",
    "Renewal_in_Days", "Product_Depth", "CLV_Lakhs", "SLA_Compliance",
    "NPS_Score", "Expansion_Potential", "Tenure_Years", "Churn_Label",
    "Health_Score", "Health_Category", "Cluster", "Upsell_Category"
]

missing = [c for c in required_cols if c not in df.columns]
if missing:
    st.warning(f"These expected columns are missing from the dataset: {missing}")

# --------------------------
# Sidebar Filters
# --------------------------
st.sidebar.subheader("Filters")

industries = ["All"] + sorted(df["Industry"].dropna().unique().tolist())
selected_industry = st.sidebar.selectbox("Industry", industries)

health_cats = ["All"] + sorted(df["Health_Category"].dropna().unique().tolist())
selected_health = st.sidebar.selectbox("Health Category", health_cats)

clusters = ["All"] + sorted(df["Cluster"].dropna().unique().tolist())
selected_cluster = st.sidebar.selectbox("Cluster Segment", clusters)

upsell_cats = ["All"] + sorted(df["Upsell_Category"].dropna().unique().tolist())
selected_upsell = st.sidebar.selectbox("Upsell Category", upsell_cats)

# Apply filters
filtered_df = df.copy()

if selected_industry != "All":
    filtered_df = filtered_df[filtered_df["Industry"] == selected_industry]

if selected_health != "All":
    filtered_df = filtered_df[filtered_df["Health_Category"] == selected_health]

if selected_cluster != "All":
    filtered_df = filtered_df[filtered_df["Cluster"] == selected_cluster]

if selected_upsell != "All":
    filtered_df = filtered_df[filtered_df["Upsell_Category"] == selected_upsell]

if filtered_df.empty:
    st.warning("No records match the current filters.")
    st.stop()

# --------------------------
# Top KPIs
# --------------------------
total_accounts = len(filtered_df)
total_revenue = filtered_df["Monthly_Revenue"].sum()
avg_health = filtered_df["Health_Score"].mean()
churn_rate = filtered_df["Churn_Label"].mean()  # proportion
upsell_high_count = (filtered_df["Upsell_Category"] == "High Upsell Potential").sum()

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Accounts", total_accounts)
col2.metric("Total Monthly Revenue", f"₹{int(total_revenue):,}")
col3.metric("Avg Health Score", f"{avg_health:.1f}")
col4.metric("Churn Rate", f"{churn_rate*100:.1f}%")
col5.metric("High Upsell Potential Accounts", upsell_high_count)

st.markdown("---")

# --------------------------
# Layout: 2 Tabs
# --------------------------
tab1, tab2, tab3 = st.tabs(["Portfolio Overview", "Risk & Upsell", "Account 360"])

# ==========================
# TAB 1: Portfolio Overview
# ==========================
with tab1:
    st.subheader("Portfolio Overview")

    # Health by Industry
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("**Average Health Score by Industry**")
        health_by_ind = filtered_df.groupby("Industry")["Health_Score"].mean().sort_values()
        st.bar_chart(health_by_ind)

    with col_b:
        st.markdown("**Churn Rate by Industry**")
        churn_by_ind = filtered_df.groupby("Industry")["Churn_Label"].mean().sort_values()
        st.bar_chart(churn_by_ind)

    st.markdown("### Health Score Distribution")
    st.histogram = st.bar_chart(
        filtered_df["Health_Score"].value_counts().sort_index()
    )

    st.markdown("### Accounts by Health Category")
    health_counts = filtered_df["Health_Category"].value_counts()
    st.bar_chart(health_counts)

# ==========================
# TAB 2: Risk & Upsell
# ==========================
with tab2:
    st.subheader("Risk & Upsell Insights")

    col_r1, col_r2 = st.columns(2)

    # High Risk Accounts Table
    with col_r1:
        st.markdown("**Top High-Risk Accounts (Churn / Low Health)**")
        risk_df = filtered_df.copy()
        if "Satisfaction_Index" in risk_df.columns:
            risk_df = risk_df.sort_values(
                ["Churn_Label", "Health_Score", "Satisfaction_Index"],
                ascending=[False, True, True]
            )
        else:
            risk_df = risk_df.sort_values(
                ["Churn_Label", "Health_Score"],
                ascending=[False, True]
            )

        st.dataframe(
            risk_df[
                [
                    "Account_ID", "Industry", "Monthly_Revenue",
                    "Health_Score", "Health_Category",
                    "Churn_Label", "Usage_Rate",
                    "Tickets_30D", "SLA_Compliance",
                    "Renewal_in_Days"
                ]
            ].head(20),
            use_container_width=True
        )

    # Upsell Targets
    with col_r2:
        st.markdown("**Top Upsell Target Accounts**")
        if "Upsell_Category" in filtered_df.columns:
            upsell_df = filtered_df[filtered_df["Upsell_Category"] == "High Upsell Potential"].copy()
            upsell_df = upsell_df.sort_values(
                ["CLV_Lakhs", "Usage_Rate", "Engagement_Score"],
                ascending=False
            )
            st.dataframe(
                upsell_df[
                    [
                        "Account_ID", "Industry", "Monthly_Revenue",
                        "CLV_Lakhs", "Usage_Rate",
                        "Product_Depth", "Expansion_Potential",
                        "Health_Score", "Upsell_Category"
                    ]
                ].head(20),
                use_container_width=True
            )
        else:
            st.info("Upsell category not available in this dataset.")

    st.markdown("### Usage vs Health (All Filtered Accounts)")
    st.scatter_chart(filtered_df[["Usage_Rate", "Health_Score"]])

# ==========================
# TAB 3: Account 360 View
# ==========================
with tab3:
    st.subheader("Account 360° View")

    account_ids = filtered_df["Account_ID"].unique().tolist()
    selected_account = st.selectbox("Select an Account", account_ids)

    acc_df = filtered_df[filtered_df["Account_ID"] == selected_account].iloc[0]

    # Top summary
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Account ID", acc_df["Account_ID"])
    c2.metric("Industry", acc_df["Industry"])
    c3.metric("Monthly Revenue", f"₹{int(acc_df['Monthly_Revenue']):,}")
    c4.metric("CLV (Lakhs)", f"{acc_df['CLV_Lakhs']:.1f}")

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Health Score", f"{acc_df['Health_Score']:.1f}")
    c6.metric("Health Category", acc_df["Health_Category"])
    c7.metric("Churn Flag", "Yes" if acc_df["Churn_Label"] == 1 else "No")
    if "Upsell_Category" in acc_df:
        c8.metric("Upsell Potential", acc_df["Upsell_Category"])

    st.markdown("### Operational & Experience Metrics")
    col_o1, col_o2, col_o3 = st.columns(3)

    col_o1.write(f"**Usage Rate (%):** {acc_df['Usage_Rate']}")
    col_o1.write(f"**Product Depth:** {acc_df['Product_Depth']}")
    col_o1.write(f"**Tenure (Years):** {acc_df['Tenure_Years']}")

    col_o2.write(f"**Tickets (30D):** {acc_df['Tickets_30D']}")
    col_o2.write(f"**Resolution Time (hrs):** {acc_df['Resolution_Time_hrs']}")
    col_o2.write(f"**SLA Compliance (%):** {acc_df['SLA_Compliance']}")

    col_o3.write(f"**Sentiment Score (1–5):** {acc_df['Sentiment_Score']}")
    col_o3.write(f"**NPS Score:** {acc_df['NPS_Score']}")
    col_o3.write(f"**Engagement Score (1–10):** {acc_df['Engagement_Score']}")

    if "Satisfaction_Index" in acc_df:
        st.markdown(f"**Satisfaction Index (composite):** {acc_df['Satisfaction_Index']:.2f}")

    st.markdown("### Recommended Focus (Conceptual Rules)")
    rec_points = []

    # Simple rule-based recommendations
    if acc_df["Health_Score"] < 50:
        rec_points.append("- Health is low: schedule a governance review and root-cause analysis.")
    if acc_df["Churn_Label"] == 1:
        rec_points.append("- High churn risk: prepare a retention plan and review SLA / support experience.")
    if acc_df["Usage_Rate"] < 60:
        rec_points.append("- Low usage: consider product training or use-case workshops.")
    if acc_df["Expansion_Potential"] >= 8 and acc_df["Health_Score"] >= 60:
        rec_points.append("- Strong upsell potential: propose additional modules or higher service tier.")
    if acc_df["NPS_Score"] < 0:
        rec_points.append("- NPS is negative: investigate specific pain points from client feedback.")

    if not rec_points:
        rec_points.append("- Account is relatively healthy; focus on relationship deepening and strategic growth.")

    for p in rec_points:
        st.write(p)
