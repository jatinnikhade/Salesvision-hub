
import pandas as pd
import os

# Project paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
csv_path = os.path.join(BASE_DIR, "data", "cleaned_superstore.csv")

# Load cleaned dataset
df = pd.read_csv(csv_path, encoding="latin1")

# Convert dates
df["Order Date"] = pd.to_datetime(df["Order Date"])

# 1. Total Sales
total_sales = df["Sales"].sum()

# 2. Total Profit
total_profit = df["Profit"].sum()

# 3. Total Orders
total_orders = df["Order ID"].nunique()

# 4. Average Order Value
average_order_value = total_sales / total_orders

# 5. Best Selling Products
best_products = (
    df.groupby("Product Name")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

# 6. Regional Sales
regional_sales = (
    df.groupby("Region")["Sales"]
    .sum()
    .sort_values(ascending=False)
)

# 7. Category Sales
category_sales = (
    df.groupby("Category")["Sales"]
    .sum()
    .sort_values(ascending=False)
)

# 8. Monthly Sales
df["Month"] = df["Order Date"].dt.to_period("M").astype(str)

monthly_sales = df.groupby("Month")["Sales"].sum()

# Display results
print("\n========== SALESVISION ANALYSIS ==========")

print("\nTotal Sales:", round(total_sales, 2))
print("Total Profit:", round(total_profit, 2))
print("Total Orders:", total_orders)
print("Average Order Value:", round(average_order_value, 2))

print("\nTop 10 Products:")
print(best_products)

print("\nRegional Sales:")
print(regional_sales)

print("\nCategory Sales:")
print(category_sales)

print("\nMonthly Sales:")
print(monthly_sales)

print("\n========== ANALYSIS COMPLETED ==========")
