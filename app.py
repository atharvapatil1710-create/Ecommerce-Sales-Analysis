
import streamlit as st
import pandas as pd
import plotly.express as px

# PAGE CONFIG
st.set_page_config(
    page_title="Ecommerce Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# HEADER
st.title("Ecommerce Analytics Dashboard")
st.caption("Sales Performance | Business Intelligence | Data Insights")

# CSV UPLOAD
st.sidebar.header("Upload Your Dataset")

uploaded_file = st.sidebar.file_uploader(
    "Upload CSV File",
    type=["csv"]
)

try:
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file, encoding="latin1")
    else:
        df = pd.read_csv("Sample - Superstore.csv", encoding="latin1")

    # DATA PREPARATION
    df["Order Date"] = pd.to_datetime(df["Order Date"])

    # SIDEBAR INFORMATION
    st.sidebar.divider()
    st.sidebar.subheader("About This Project")
    st.sidebar.write(
        "Interactive Ecommerce Analytics Dashboard "
        "built using Python, Pandas, Plotly and Streamlit."
    )
    st.sidebar.caption("Data Analytics Portfolio Project")

    # FILTERS
    st.sidebar.header("Dashboard Filters")

    min_date = df["Order Date"].min().date()
    max_date = df["Order Date"].max().date()

    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    regions = st.sidebar.multiselect(
        "Select Region",
        df["Region"].unique(),
        default=list(df["Region"].unique())
    )

    categories = st.sidebar.multiselect(
        "Select Category",
        df["Category"].unique(),
        default=list(df["Category"].unique())
    )

    # FILTER DATA
    if len(date_range) == 2:
        start_date, end_date = date_range

        filtered_df = df[
            (df["Region"].isin(regions)) &
            (df["Category"].isin(categories)) &
            (df["Order Date"].dt.date >= start_date) &
            (df["Order Date"].dt.date <= end_date)
        ]
    else:
        filtered_df = df[
            (df["Region"].isin(regions)) &
            (df["Category"].isin(categories))
        ]

    if filtered_df.empty:
        st.warning("No data found for the selected filters.")
        st.stop()

    # KPI CALCULATIONS
    total_sales = filtered_df["Sales"].sum()
    total_profit = filtered_df["Profit"].sum()
    total_orders = filtered_df["Order ID"].nunique()
    total_quantity = filtered_df["Quantity"].sum()

    profit_margin = (
        total_profit / total_sales * 100
        if total_sales != 0 else 0
    )

    # KPI DISPLAY
    st.subheader("Business Overview")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Total Sales", f"${total_sales/1000000:.2f}M")
    col2.metric("Total Profit", f"${total_profit/1000:.1f}K")
    col3.metric("Profit Margin", f"{profit_margin:.2f}%")
    col4.metric("Total Orders", f"{total_orders:,}")
    col5.metric("Quantity Sold", f"{total_quantity:,}")

    st.divider()

    # CATEGORY AND REGION CHARTS
    left, right = st.columns(2)

    with left:
        st.subheader("Sales by Category")

        category_sales = (
            filtered_df.groupby("Category")["Sales"]
            .sum()
            .reset_index()
        )

        fig1 = px.bar(
            category_sales,
            x="Category",
            y="Sales",
            color="Category",
            title="Category-wise Sales"
        )

        st.plotly_chart(fig1, use_container_width=True)

    with right:
        st.subheader("Profit by Region")

        region_profit = (
            filtered_df.groupby("Region")["Profit"]
            .sum()
            .reset_index()
        )

        fig2 = px.bar(
            region_profit,
            x="Region",
            y="Profit",
            color="Region",
            title="Region-wise Profit"
        )

        st.plotly_chart(fig2, use_container_width=True)

    # MONTHLY PERFORMANCE
    st.subheader("Monthly Sales vs Profit Trend")

    monthly_performance = (
        filtered_df.set_index("Order Date")
        .resample("ME")[["Sales", "Profit"]]
        .sum()
        .reset_index()
    )

    fig3 = px.line(
        monthly_performance,
        x="Order Date",
        y=["Sales", "Profit"],
        markers=True,
        title="Monthly Sales vs Profit"
    )

    st.plotly_chart(fig3, use_container_width=True)

    # SALES VS PROFIT ANALYSIS
    st.subheader("Sales vs Profit Analysis")

    subcategory_analysis = (
        filtered_df.groupby("Sub-Category")[["Sales", "Profit"]]
        .sum()
        .reset_index()
    )

    fig4 = px.scatter(
        subcategory_analysis,
        x="Sales",
        y="Profit",
        size="Sales",
        color="Profit",
        hover_name="Sub-Category",
        title="Sales vs Profit by Sub-Category",
        size_max=50
    )

    st.plotly_chart(fig4, use_container_width=True)

    # TOP 10 PRODUCTS
    st.subheader("Top 10 Products by Sales")

    top_products = (
        filtered_df.groupby("Product Name")["Sales"]
        .sum()
        .nlargest(10)
        .reset_index()
    )

    fig5 = px.bar(
        top_products.sort_values("Sales"),
        x="Sales",
        y="Product Name",
        orientation="h",
        title="Top 10 Best Selling Products",
        color="Sales"
    )

    st.plotly_chart(fig5, use_container_width=True)

    # BUSINESS INSIGHTS
    st.subheader("Business Insights")

    best_category = category_sales.loc[
        category_sales["Sales"].idxmax(), "Category"
    ]

    best_region = region_profit.loc[
        region_profit["Profit"].idxmax(), "Region"
    ]

    best_product = top_products.iloc[0]["Product Name"]

    st.write(f"Highest Sales Category: {best_category}")
    st.write(f"Most Profitable Region: {best_region}")
    st.write(f"Top Selling Product: {best_product}")

    # DATA TABLE
    st.subheader("Sales Data")
    st.dataframe(filtered_df, use_container_width=True)

    # DOWNLOAD BUTTON
    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Filtered Data",
        data=csv,
        file_name="filtered_sales_data.csv",
        mime="text/csv"
    )

    st.success("Dashboard loaded successfully!")

except Exception as e:
    st.error(f"Something went wrong: {e}")
