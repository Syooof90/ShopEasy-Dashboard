import streamlit as st
import pandas as pd

# Page Title
st.title("ShopEasy Sales Analytics Dashboard")

# Load Dataset
df = pd.read_csv("sales.csv")

# Convert Date Column
df["Date_of_Sale"] = pd.to_datetime(df["Date_of_Sale"])

df["Unit_Price"] = pd.to_numeric(
    df["Unit_Price"].astype(str).str.replace(r"[RM,\s]", "", regex=True)
)
# Sidebar Filters
st.sidebar.header("Filters")

category = st.sidebar.selectbox(
    "Select Category",
    ["All"] + list(df["Category"].unique())
)

start_date = st.sidebar.date_input(
    "Start Date",
    df["Date_of_Sale"].min()
)

end_date = st.sidebar.date_input(
    "End Date",
    df["Date_of_Sale"].max()
)

# Apply Filters
filtered_df = df.copy()

if category != "All":
    filtered_df = filtered_df[
        filtered_df["Category"] == category
    ]

filtered_df = filtered_df[
    (filtered_df["Date_of_Sale"] >= pd.to_datetime(start_date)) &
    (filtered_df["Date_of_Sale"] <= pd.to_datetime(end_date))
]

# Revenue Calculation
filtered_df["Revenue"] = (
    filtered_df["Quantity_Sold"] *
    filtered_df["Unit_Price"]
)

# Business Metrics
total_revenue = filtered_df["Revenue"].sum()
total_units = filtered_df["Quantity_Sold"].sum()
average_price = filtered_df["Unit_Price"].mean()

# Metric Cards
col1, col2, col3 = st.columns(3)

col1.metric("Total Revenue (RM)", f"{total_revenue:.2f}")
col2.metric("Total Units Sold", int(total_units))
col3.metric("Average Selling Price", f"{average_price:.2f}")

# Data Table
st.subheader("Sales Dataset")
st.dataframe(filtered_df)
# Visualization Section
st.subheader("Sales Visualizations")

# Bar Chart: Revenue by Category
revenue_by_category = filtered_df.groupby("Category")["Revenue"].sum()

st.write("Revenue by Product Category")
st.bar_chart(revenue_by_category)

# Line Chart: Sales Trend Over Time
sales_trend = filtered_df.groupby("Date_of_Sale")["Revenue"].sum()

st.write("Sales Trend Over Time")
st.line_chart(sales_trend)

# Pie Chart: Category Revenue Share
st.write("Category Revenue Share")

import matplotlib.pyplot as plt

fig, ax = plt.subplots()
ax.pie(
    revenue_by_category,
    labels=revenue_by_category.index,
    autopct="%1.1f%%"
)
ax.set_title("Revenue Share by Category")

st.pyplot(fig)
# Inventory Management Section
st.header("Inventory Management")

inventory_df = pd.read_csv("inventory.csv")

threshold = st.slider(
    "Select Stock Threshold",
    min_value=1,
    max_value=50,
    value=20
)

# Functional Programming
low_stock = list(
    filter(
        lambda x: x["Stock_Quantity"] < threshold,
        inventory_df.to_dict("records")
    )
)

if low_stock:
    st.warning(
        f"{len(low_stock)} products are below the stock threshold!"
    )

    st.write("Low Stock Products")
    st.dataframe(pd.DataFrame(low_stock))

inventory_df["Stock Status"] = inventory_df["Stock_Quantity"].apply(
    lambda x: "Low Stock" if x < threshold else "In Stock"
)

st.subheader("Inventory Table")
st.dataframe(inventory_df)
