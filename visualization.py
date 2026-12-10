
import pandas as pd
import matplotlib.pyplot as plt
import os

# Project paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

data_path = os.path.join(BASE_DIR, "data", "cleaned_superstore.csv")

# Create charts folder
charts_dir = os.path.join(BASE_DIR, "charts")
os.makedirs(charts_dir, exist_ok=True)

# Load dataset
df = pd.read_csv(data_path, encoding="latin1")

df["Order Date"] = pd.to_datetime(df["Order Date"])

print("Dataset Loaded:", df.shape)

# --------------------------------
# 1. SALES BY CATEGORY
# --------------------------------

category_sales = df.groupby("Category")["Sales"].sum()

plt.figure(figsize=(8, 5))
category_sales.plot(kind="bar")

plt.title("Sales by Category")
plt.xlabel("Category")
plt.ylabel("Total Sales")
plt.tight_layout()

plt.savefig(os.path.join(charts_dir, "category_sales.png"))
plt.close()


# --------------------------------
# 2. SALES BY REGION
# --------------------------------

region_sales = df.groupby("Region")["Sales"].sum()

plt.figure(figsize=(8, 5))
region_sales.plot(kind="bar")

plt.title("Sales by Region")
plt.xlabel("Region")
plt.ylabel("Total Sales")
plt.tight_layout()

plt.savefig(os.path.join(charts_dir, "region_sales.png"))
plt.close()


# --------------------------------
# 3. MONTHLY SALES TREND
# --------------------------------

df["Month"] = df["Order Date"].dt.to_period("M").astype(str)

monthly_sales = df.groupby("Month")["Sales"].sum()

plt.figure(figsize=(12, 5))
monthly_sales.plot(kind="line", marker="o")

plt.title("Monthly Sales Trend")
plt.xlabel("Month")
plt.ylabel("Total Sales")
plt.xticks(rotation=45)

plt.tight_layout()

plt.savefig(os.path.join(charts_dir, "monthly_sales.png"))
plt.close()


# --------------------------------
# 4. TOP 10 PRODUCTS
# --------------------------------

top_products = (
    df.groupby("Product Name")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

plt.figure(figsize=(10, 6))
top_products.sort_values().plot(kind="barh")

plt.title("Top 10 Products by Sales")
plt.xlabel("Total Sales")
plt.ylabel("Product Name")

plt.tight_layout()

plt.savefig(os.path.join(charts_dir, "top_products.png"))
plt.close()


# --------------------------------
# 5. PROFIT BY CATEGORY
# --------------------------------

category_profit = df.groupby("Category")["Profit"].sum()

plt.figure(figsize=(7, 7))
category_profit.plot(kind="pie", autopct="%1.1f%%")

plt.title("Profit by Category")
plt.ylabel("")

plt.tight_layout()

plt.savefig(os.path.join(charts_dir, "category_profit.png"))
plt.close()


print("\n================================")
print("SALESVISION VISUALIZATION DONE!")
print("================================")

print("Charts saved inside:", charts_dir)

print("\nGenerated Charts:")
print(os.listdir(charts_dir))
