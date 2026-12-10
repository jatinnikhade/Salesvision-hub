from flask import request
from datetime import datetime
from flask import request, jsonify, Response
from flask import Flask, jsonify
from flask_cors import CORS
import pandas as pd
import os

app = Flask(__name__)
CORS(app)

# Dataset path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(
    BASE_DIR, "data", "cleaned_superstore.csv"
)

# Load dataset
df = pd.read_csv(DATA_PATH, encoding="latin1")

df["Order Date"] = pd.to_datetime(
    df["Order Date"], errors="coerce"
)

print("SalesVision Dataset Loaded:", df.shape)


# --------------------------------
# HOME API
# --------------------------------

@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to SalesVision API",
        "status": "Running Successfully"
    })


# --------------------------------
# 1. SALES SUMMARY
# --------------------------------

@app.route("/api/summary")
def summary():

    return jsonify({
        "total_sales": round(float(df["Sales"].sum()), 2),
        "total_profit": round(float(df["Profit"].sum()), 2),
        "total_orders": int(df["Order ID"].nunique()),
        "total_customers": int(df["Customer ID"].nunique()),
        "average_order_value": round(
            float(df["Sales"].sum() / df["Order ID"].nunique()), 2
        )
    })


# --------------------------------
# 2. CATEGORY SALES
# --------------------------------

@app.route("/api/category-sales")
def category_sales():

    data = (
        df.groupby("Category")["Sales"]
        .sum()
        .reset_index()
    )

    return jsonify(data.to_dict(orient="records"))


# --------------------------------
# 3. REGION SALES
# --------------------------------

@app.route("/api/region-sales")
def region_sales():

    data = (
        df.groupby("Region")["Sales"]
        .sum()
        .reset_index()
    )

    return jsonify(data.to_dict(orient="records"))


# --------------------------------
# 4. MONTHLY SALES
# --------------------------------

@app.route("/api/monthly-sales")
def monthly_sales():

    temp = df.dropna(subset=["Order Date"]).copy()

    temp["Month"] = (
        temp["Order Date"].dt.to_period("M").astype(str)
    )

    data = (
        temp.groupby("Month")["Sales"]
        .sum()
        .reset_index()
    )

    return jsonify(data.to_dict(orient="records"))


# --------------------------------
# 5. TOP 10 PRODUCTS
# --------------------------------

@app.route("/api/top-products")
def top_products():

    data = (
        df.groupby("Product Name")["Sales"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    return jsonify(data.to_dict(orient="records"))


# --------------------------------
# 6. CATEGORY PROFIT
# --------------------------------

@app.route("/api/category-profit")
def category_profit():

    data = (
        df.groupby("Category")["Profit"]
        .sum()
        .reset_index()
    )

    return jsonify(data.to_dict(orient="records"))


# --------------------------------
# 7. FILTER DATA BY CATEGORY
# --------------------------------

@app.route("/api/filter")
def filter_data():

    category = request.args.get("category")
    region = request.args.get("region")
    search = request.args.get("search")

    filtered = df.copy()

    if category and category != "All":
        filtered = filtered[
            filtered["Category"] == category
        ]

    if region and region != "All":
        filtered = filtered[
            filtered["Region"] == region
        ]

    if search:
        filtered = filtered[
            filtered["Product Name"].str.contains(
                search, case=False, na=False
            )
        ]

    return jsonify({
        "total_sales": round(float(filtered["Sales"].sum()), 2),
        "total_profit": round(float(filtered["Profit"].sum()), 2),
        "total_orders": int(filtered["Order ID"].nunique()),
        "records": filtered.head(100).to_dict(orient="records"),
        "total_records": len(filtered)
    })


# --------------------------------
# 8. DOWNLOAD SALES REPORT
# --------------------------------

from flask import Response
import io

@app.route("/api/export")
def export_data():

    output = io.StringIO()

    df.to_csv(output, index=False)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=salesvision_report.csv"
        }
    )

# --------------------------------
# STEP 9: ADVANCED ANALYTICS
# --------------------------------

@app.route("/api/advanced-analytics")
def advanced_analytics():

    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")
    category_name = request.args.get("category")
    region_name = request.args.get("region")

    filtered = df.copy()

    filtered["Order Date"] = pd.to_datetime(
        filtered["Order Date"], errors="coerce"
    )

    if start_date:
        filtered = filtered[
            filtered["Order Date"] >= pd.to_datetime(start_date)
        ]

    if end_date:
        filtered = filtered[
            filtered["Order Date"] <=
            pd.to_datetime(end_date) + pd.Timedelta(days=1)
        ]

    if category_name and category_name != "All":
        filtered = filtered[
            filtered["Category"] == category_name
        ]

    if region_name and region_name != "All":
        filtered = filtered[
            filtered["Region"] == region_name
        ]

    # Summary
    total_sales = float(filtered["Sales"].sum())
    total_profit = float(filtered["Profit"].sum())

    total_orders = int(filtered["Order ID"].nunique())

    # Category analysis
    category_data = (
        filtered.groupby("Category")[["Sales", "Profit"]]
        .sum()
        .reset_index()
        .to_dict(orient="records")
    )

    # Region analysis
    region_data = (
        filtered.groupby("Region")["Sales"]
        .sum()
        .reset_index()
        .to_dict(orient="records")
    )

    # Monthly analysis
    filtered["Month"] = (
        filtered["Order Date"].dt.to_period("M").astype(str)
    )

    monthly_data = (
        filtered.groupby("Month")[["Sales", "Profit"]]
        .sum()
        .reset_index()
        .to_dict(orient="records")
    )

    # Top products
    top_products = (
        filtered.groupby("Product Name")["Sales"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
        .to_dict(orient="records")
    )

    # Lowest-profit products
    worst_products = (
        filtered.groupby("Product Name")["Profit"]
        .sum()
        .sort_values()
        .head(5)
        .reset_index()
        .to_dict(orient="records")
    )

    return jsonify({
        "summary": {
            "total_sales": round(total_sales, 2),
            "total_profit": round(total_profit, 2),
            "total_orders": total_orders,
            "profit_margin": round(
                (total_profit / total_sales * 100)
                if total_sales else 0, 2
            )
        },
        "category": category_data,
        "region": region_data,
        "monthly": monthly_data,
        "top_products": top_products,
        "worst_products": worst_products,
        "total_records": len(filtered)
    })


# --------------------------------
# BUSINESS INSIGHTS
# --------------------------------

@app.route("/api/insights")
def business_insights():

    total_sales = float(df["Sales"].sum())
    total_profit = float(df["Profit"].sum())

    category_profit = (
        df.groupby("Category")["Profit"].sum()
    )

    region_sales = (
        df.groupby("Region")["Sales"].sum()
    )

    product_profit = (
        df.groupby("Product Name")["Profit"].sum()
    )

    best_category = category_profit.idxmax()
    best_region = region_sales.idxmax()
    worst_product = product_profit.idxmin()

    insights = [
        f"{best_category} is the highest-profit category.",
        f"{best_region} generates the highest regional sales.",
        f"{worst_product} has the lowest total product profit.",
        f"Overall profit margin is {round(total_profit / total_sales * 100, 2) if total_sales else 0}%."
    ]

    return jsonify({
        "insights": insights
    })


@app.route("/api/export-filtered")
def export_filtered():

    filtered = df.copy()

    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")
    category_name = request.args.get("category")
    region_name = request.args.get("region")
    search = request.args.get("search")

    filtered["Order Date"] = pd.to_datetime(
        filtered["Order Date"], errors="coerce"
    )

    if start_date:
        filtered = filtered[
            filtered["Order Date"] >= pd.to_datetime(start_date)
        ]

    if end_date:
        filtered = filtered[
            filtered["Order Date"] < (
                pd.to_datetime(end_date) + pd.Timedelta(days=1)
            )
        ]

    if category_name and category_name != "All":
        filtered = filtered[
            filtered["Category"] == category_name
        ]

    if region_name and region_name != "All":
        filtered = filtered[
            filtered["Region"] == region_name
        ]

    if search:
        filtered = filtered[
            filtered["Product Name"].str.contains(
                search, case=False, na=False
            )
        ]

    output = filtered.to_csv(index=False)

    return Response(
        output,
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=salesvision_filtered_report.csv"
        }
    )





# --------------------------------
# RUN SERVER
# --------------------------------

if __name__ == "__main__":
    app.run(debug=True, port=5000)
