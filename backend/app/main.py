
import sys
import subprocess
from pathlib import Path
from datetime import datetime

import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import text

from database.connection import engine


app = FastAPI(
    title="CafePulse API",
    description="Cafe Sales and Business Analytics",
    version="1.0"
)

PROJECT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_DIR / "data" / "processed"


# ---------- REQUEST MODEL ----------

class OrderRequest(BaseModel):
    customer_id: int
    product_id: int
    quantity: int
    payment_method: str
    order_type: str


# ---------- HOME ----------

@app.get("/")
def home():
    return {"message": "Welcome to CafePulse API"}


# ---------- DATABASE HEALTH ----------

@app.get("/health")
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {"database": "Connected"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ---------- SALES SUMMARY ----------

@app.get("/sales/summary")
def sales_summary():

    query = text("""
        SELECT
            COUNT(DISTINCT order_id) AS total_orders,
            COALESCE(SUM(revenue), 0) AS total_revenue,
            COALESCE(SUM(quantity), 0) AS items_sold
        FROM order_items
    """)

    with engine.connect() as connection:
        result = connection.execute(query).mappings().first()

    return dict(result)


# ---------- CUSTOMER SEGMENTS ----------

@app.get("/customers/segments")
def get_customer_segments():
    file_path = DATA_DIR / "customer_segments.csv"

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Customer segmentation file not found. Refresh analytics first."
        )

    df = pd.read_csv(file_path)

    return {
        "total_customers": len(df),
        "segments": df.replace({float("nan"): None}).to_dict(orient="records")
    }

# ---------- SALES FORECAST ----------

@app.get("/sales/forecast")
def sales_forecast():

    file_path = DATA_DIR / "sales_predictions.csv"

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Sales forecast file not found"
        )

    df = pd.read_csv(file_path)
    df["sales_date"] = pd.to_datetime(
        df["sales_date"]
    ).dt.strftime("%Y-%m-%d")

    return {
        "forecast_days": len(df),
        "predictions": df.to_dict(orient="records")
    }


# ---------- ADD NEW ORDER ----------

@app.post("/orders/add")
def add_order(order: OrderRequest):

    if order.quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be positive"
        )

    try:
        with engine.begin() as connection:

            customer = connection.execute(
                text("""
                    SELECT customer_id
                    FROM customers
                    WHERE customer_id = :id
                """),
                {"id": order.customer_id}
            ).first()

            if not customer:
                raise HTTPException(
                    status_code=404,
                    detail="Customer not found"
                )

            product = connection.execute(
                text("""
                    SELECT price
                    FROM menu
                    WHERE product_id = :id
                """),
                {"id": order.product_id}
            ).first()

            if not product:
                raise HTTPException(
                    status_code=404,
                    detail="Product not found"
                )

            price = float(product.price)
            revenue = price * order.quantity

            order_id = connection.execute(
                text("""
                    SELECT COALESCE(MAX(order_id), 0) + 1
                    FROM orders
                """)
            ).scalar()

            item_id = connection.execute(
                text("""
                    SELECT COALESCE(MAX(order_item_id), 0) + 1
                    FROM order_items
                """)
            ).scalar()

            connection.execute(
                text("""
                    INSERT INTO orders
                    (
                        order_id,
                        customer_id,
                        order_datetime,
                        payment_method,
                        order_type
                    )
                    VALUES
                    (
                        :oid, :cid, :dt, :payment, :type
                    )
                """),
                {
                    "oid": order_id,
                    "cid": order.customer_id,
                    "dt": datetime.now(),
                    "payment": order.payment_method,
                    "type": order.order_type
                }
            )

            connection.execute(
                text("""
                    INSERT INTO order_items
                    (
                        order_item_id,
                        order_id,
                        product_id,
                        quantity,
                        unit_price,
                        revenue
                    )
                    VALUES
                    (
                        :iid, :oid, :pid, :qty, :price, :revenue
                    )
                """),
                {
                    "iid": item_id,
                    "oid": order_id,
                    "pid": order.product_id,
                    "qty": order.quantity,
                    "price": price,
                    "revenue": revenue
                }
            )

        return {
            "message": "Order added successfully",
            "order_id": order_id,
            "revenue": revenue
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ---------- REFRESH ANALYTICS ----------

@app.post("/analytics/refresh")
def refresh_analytics():

    steps = [
        ["-m", "pipeline.clean_data"],
        ["-m", "pipeline.load_data"],
        ["-m", "ml.segment_customers"],
        ["-m", "ml.predict_sales"]
    ]

    completed_steps = []

    try:
        for command in steps:

            result = subprocess.run(
                [sys.executable] + command,
                cwd=PROJECT_DIR,
                capture_output=True,
                text=True,
                timeout=300
            )

            if result.returncode != 0:
                raise RuntimeError(
                    result.stderr or result.stdout
                )

            completed_steps.append(command[-1])

        return {
            "status": "success",
            "message": "Analytics refreshed successfully",
            "completed_steps": completed_steps,
            "refreshed_at": datetime.now().isoformat()
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Analytics refresh failed: {str(e)}"
        )
