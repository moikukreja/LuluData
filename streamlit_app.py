import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# ---------------------------
# Generate Synthetic Dataset
# ---------------------------

np.random.seed(42)

categories = ["Clothing", "Grocery", "Electronics"]
genders = ["Male", "Female"]
loyalty_tiers = ["Silver", "Gold", "Platinum"]

data = {
    "Transaction_ID": np.arange(1, 101),
    "Category": np.random.choice(categories, 100),
    "Sales_Amount": np.random.randint(50, 2000, 100),
    "Customer_Age": np.random.randint(18, 65, 100),
    "Gender": np.random.choice(genders, 100),
    "Loyalty_Tier": np.random.choice(loyalty_tiers, 100),
    "Ad_Budget": np.random.randint(500, 5000, 100),
    "Transaction_Date": pd.date_range(start="2023-01-01", periods=100, freq="D")
}

df = pd.DataFrame(data)

# Create Age Groups
bins = [18, 25, 35, 45, 55, 65]
labels = ["18-24", "25-34", "35-44", "45-54", "55-64"]
df["Age_Group"] = pd.cut(df["Customer_Age"], bins=bins, labels=labels, right=False)

# ---------------------------
# Streamlit Dashboard Layout
# ---------------------------

st.set_page_config(page_title="Lulu UAE Sales Dashboard", layout="wide")

st.title("📊 Lulu UAE - Sales Dashboard")
st.markdown("Analyze **Sales Performance** across demographics, categories, advertisement spend, and monthly trends.")

# Sidebar Filters
st.sidebar.header("🔍 Filters")
category_filter = st.sidebar.multiselect("Select Category", categories, default=categories)
gender_filter = st.sidebar.multiselect("Select Gender", genders, default=genders)
loyalty_filter = st.sidebar.multiselect("Select Loyalty Tier", loyalty_tiers, default=loyalty_tiers)
age_filter = st.sidebar.multiselect("Select Age Group", df["Age_Group"].unique(), default=df["Age_Group"].unique())

# Apply filters
filtered_df = df[
    (df["Category"].isin(category_filter)) &
    (df["Gender"].isin(gender_filter)) &
    (df["Loyalty_Tier"].isin(loyalty_filter)) &
    (df["Age_Group"].isin(age_filter))
]

# ---------------------------
# KPI Cards
# ---------------------------
total_sales = filtered_df["Sales_Amount"].sum()
avg_sales = filtered_df["Sales_Amount"].mean()
total_transactions = filtered_df.shape[0]

col1, col2, col3 = st.columns(3)
col1.metric("💰 Total Sales (AED)", f"{total_sales:,.0f}")
col2.metric("📈 Avg Transaction (AED)", f"{avg_sales:,.0f}")
col3.metric("🛒 Transactions", f"{total_transactions}")

# ---------------------------
# Charts
# ---------------------------

# Sales by Category
fig_category = px.bar(
    filtered_df.groupby("Category")["Sales_Amount"].sum().reset_index(),
    x="Category", y="Sales_Amount", color="Category",
    title="Sales by Category", text_auto=True
)

# Sales by Age Group
fig_age = px.bar(
    filtered_df.groupby("Age_Group")["Sales_Amount"].sum().reset_index(),
    x="Age_Group", y="Sales_Amount", color="Age_Group",
    title="Sales by Age Group", text_auto=True
)

# Sales by Loyalty Tier
fig_loyalty = px.pie(
    filtered_df, names="Loyalty_Tier", values="Sales_Amount",
    title="Sales Distribution by Loyalty Tier"
)

# Ad Budget vs Sales (Scatter)
fig_ads = px.scatter(
    filtered_df, x="Ad_Budget", y="Sales_Amount", color="Category",
    size="Sales_Amount", hover_data=["Loyalty_Tier", "Age_Group"],
    title="Ad Budget vs Sales"
)

# Monthly Sales vs Ad Budget
monthly_df = (
    filtered_df.groupby(pd.Grouper(key="Transaction_Date", freq="M"))
    .agg({"Sales_Amount": "sum", "Ad_Budget": "sum"})
    .reset_index()
)
fig_monthly = px.line(
    monthly_df, x="Transaction_Date", y=["Sales_Amount", "Ad_Budget"],
    markers=True, title="📅 Monthly Sales vs Advertisement Spend"
)

# Layout: Two Rows of Charts
st.plotly_chart(fig_category, use_container_width=True)
col1, col2 = st.columns(2)
col1.plotly_chart(fig_age, use_container_width=True)
col2.plotly_chart(fig_loyalty, use_container_width=True)
st.plotly_chart(fig_ads, use_container_width=True)
st.plotly_chart(fig_monthly, use_container_width=True)

# ---------------------------
# Raw Data Option
# ---------------------------
with st.expander("📄 View Raw Data"):
    st.dataframe(filtered_df)
