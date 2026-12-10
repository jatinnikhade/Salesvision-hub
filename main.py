
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pathlib import Path
from datetime import datetime
from typing import Optional
import pandas as pd
import io

app = FastAPI(
    title="SalesVision API",
    description="Interactive Sales Analytics and Executive Dashboard",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data" / "Superstore.csv"

df = pd.DataFrame()


def load_data():
    global df

    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {CSV_PATH}")

    data = pd.read_csv(CSV_PATH, encoding="latin1")
    data.columns = data.columns.str.strip()

    required = [
        "Order Date", "Sales", "Profit", "Quantity",
        "Category", "Region", "Product Name", "Order ID"
    ]

    missing = [col for col in required if col not in data.columns]

    if missing:
        raise ValueError(f"Missing CSV columns: {missing}")

    data["Order Date"] = pd.to_datetime(
        data["Order Date"], errors="coerce"
    )

    for col in ["Sales", "Profit", "Quantity", "Discount"]:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce").fillna(0)

    data = data.dropna(
        subset=["Order Date", "Category", "Region", "Product Name"]
    )

    df = data.reset_index(drop=True)


@app.on_event("startup")
def startup():
    load_data()


def filtered_data(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    category: Optional[str] = None,
    region: Optional[str] = None,
    search: Optional[str] = None
):
    data = df.copy()

    if start_date:
        start = pd.to_datetime(start_date, errors="coerce")
        if pd.isna(start):
            raise HTTPException(400, "Invalid start_date")
        data = data[data["Order Date"] >= start]

    if end_date:
        end = pd.to_datetime(end_date, errors="coerce")
        if pd.isna(end):
            raise HTTPException(400, "Invalid end_date")
        data = data[data["Order Date"] < end + pd.Timedelta(days=1)]

    if start_date and end_date:
        if pd.to_datetime(start_date) > pd.to_datetime(end_date):
            raise HTTPException(400, "Start date cannot be after end date")

    if category and category.lower() != "all":
        data = data[
            data["Category"].astype(str).str.lower() == category.lower()
        ]

    if region and region.lower() != "all":
        data = data[
            data["Region"].astype(str).str.lower() == region.lower()
        ]

    if search:
        mask = (
            data["Product Name"].astype(str).str.contains(
                search, case=False, na=False
            )
        )

        if "Sub-Category" in data.columns:
            mask |= data["Sub-Category"].astype(str).str.contains(
                search, case=False, na=False
            )

        if "Order ID" in data.columns:
            mask |= data["Order ID"].astype(str).str.contains(
                search, case=False, na=False
            )

        data = data[mask]

    return data


def kpi_data(data):
    return {
        "total_sales": round(float(data["Sales"].sum()), 2),
        "total_profit": round(float(data["Profit"].sum()), 2),
        "total_orders": int(data["Order ID"].nunique()),
        "total_quantity": int(data["Quantity"].sum()),
        "profit_margin": round(
            float(data["Profit"].sum() / data["Sales"].sum() * 100), 2
        ) if data["Sales"].sum() else 0,
        "average_order_value": round(
            float(data["Sales"].sum() / data["Order ID"].nunique()), 2
        ) if data["Order ID"].nunique() else 0
    }


def common_filters(start_date, end_date, category, region, search):
    return filtered_data(start_date, end_date, category, region, search)


@app.get("/")
def home():
    return {
        "message": "Welcome to SalesVision API",
        "status": "Running",
        "version": "2.0.0"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "dataset_loaded": not df.empty,
        "rows": len(df)
    }


@app.get("/api/filters")
def get_filters():
    if df.empty:
        raise HTTPException(503, "Dataset is empty")

    return {
        "categories": sorted(df["Category"].dropna().unique().tolist()),
        "regions": sorted(df["Region"].dropna().unique().tolist()),
        "min_date": df["Order Date"].min().strftime("%Y-%m-%d"),
        "max_date": df["Order Date"].max().strftime("%Y-%m-%d")
    }


@app.get("/api/dashboard")
def dashboard(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    category: Optional[str] = None,
    region: Optional[str] = None,
    search: Optional[str] = None
):
    data = common_filters(start_date, end_date, category, region, search)

    monthly = (
        data.assign(Month=data["Order Date"].dt.to_period("M").astype(str))
        .groupby("Month", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .sort_values("Month")
    )

    category_sales = (
        data.groupby("Category", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    )

    region_sales = (
        data.groupby("Region", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    )

    products = (
        data.groupby("Product Name", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    )

    top_products = products.nlargest(10, "Sales")
    worst_products = products.nsmallest(10, "Profit")

    return {
        "kpis": kpi_data(data),
        "monthly_sales": monthly.to_dict(orient="records"),
        "category_sales": category_sales.to_dict(orient="records"),
        "region_sales": region_sales.to_dict(orient="records"),
        "top_products": top_products.to_dict(orient="records"),
        "worst_products": worst_products.to_dict(orient="records"),
        "total_records": len(data)
    }


@app.get("/api/advanced-analytics")
def advanced_analytics(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    category: Optional[str] = None,
    region: Optional[str] = None,
    search: Optional[str] = None
):
    data = common_filters(start_date, end_date, category, region, search)

    segment = (
        data.groupby("Segment", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        if "Segment" in data.columns
        else pd.DataFrame(columns=["Segment", "Sales", "Profit"])
    )

    subcategory = (
        data.groupby("Sub-Category", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        if "Sub-Category" in data.columns
        else pd.DataFrame(columns=["Sub-Category", "Sales", "Profit"])
    )

    return {
        "segments": segment.to_dict(orient="records"),
        "subcategories": subcategory.to_dict(orient="records"),
        "kpis": kpi_data(data)
    }


@app.get("/api/insights")
def insights(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    category: Optional[str] = None,
    region: Optional[str] = None,
    search: Optional[str] = None
):
    data = common_filters(start_date, end_date, category, region, search)

    if data.empty:
        return {"insights": ["No data available for the selected filters."]}

    result = []

    best_region = data.groupby("Region")["Sales"].sum().idxmax()
    best_category = data.groupby("Category")["Sales"].sum().idxmax()

    product_profit = data.groupby("Product Name")["Profit"].sum()
    best_product = product_profit.idxmax()
    worst_product = product_profit.idxmin()

    total_sales = data["Sales"].sum()
    total_profit = data["Profit"].sum()

    result.append(f"{best_region} is the highest-sales region.")
    result.append(f"{best_category} is the leading sales category.")
    result.append(f"{best_product} has the highest total product profit.")
    result.append(f"{worst_product} has the lowest total product profit.")
    result.append(f"Total sales are ₹{total_sales:,.2f}.")
    result.append(f"Total profit is ₹{total_profit:,.2f}.")

    if total_profit < 0:
        result.append("Overall profit is negative. Review pricing and costs.")

    return {"insights": result}


@app.get("/api/export")
@app.get("/api/export-filtered")
def export_data(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    category: Optional[str] = None,
    region: Optional[str] = None,
    search: Optional[str] = None
):
    data = common_filters(start_date, end_date, category, region, search)

    output = io.StringIO()
    data.to_csv(output, index=False)

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=salesvision_filtered.csv"
        }
    )


@app.get("/api/recent-orders")
def recent_orders(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    category: Optional[str] = None,
    region: Optional[str] = None,
    search: Optional[str] = None
):
    data = common_filters(start_date, end_date, category, region, search)

    columns = [
        col for col in [
            "Order ID", "Order Date", "Product Name",
            "Category", "Region", "Sales", "Profit", "Quantity"
        ] if col in data.columns
    ]

    recent = data.sort_values("Order Date", ascending=False).head(15)[columns].copy()
    recent["Order Date"] = recent["Order Date"].dt.strftime("%Y-%m-%d")

    return {"orders": recent.to_dict(orient="records")}



