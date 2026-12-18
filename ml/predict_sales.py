
import pandas as pd
import joblib

from sqlalchemy import text
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

from database.connection import engine

# 1. Fetch daily revenue from MySQL
query = text("""
    SELECT
        DATE(o.order_datetime) AS sales_date,
        SUM(oi.revenue) AS daily_revenue
    FROM orders o
    JOIN order_items oi
        ON o.order_id = oi.order_id
    GROUP BY DATE(o.order_datetime)
    ORDER BY sales_date
""")

df = pd.read_sql(query, engine)

df["sales_date"] = pd.to_datetime(df["sales_date"])

# 2. Fill missing calendar dates with zero sales
df = df.set_index("sales_date")

all_dates = pd.date_range(
    start=df.index.min(),
    end=df.index.max(),
    freq="D"
)

df = df.reindex(all_dates, fill_value=0)
df.index.name = "sales_date"
df = df.reset_index()

# 3. Create date-based features
start_date = df["sales_date"].min()

df["day_number"] = (
    df["sales_date"] - start_date
).dt.days

df["day_of_week"] = df["sales_date"].dt.day_of_week
df["month"] = df["sales_date"].dt.month
df["is_weekend"] = (
    df["day_of_week"] >= 5
).astype(int)

features = [
    "day_number",
    "day_of_week",
    "month",
    "is_weekend"
]

X = df[features]
y = df["daily_revenue"]

# 4. Split chronologically: older data for training,
# newer data for testing
split_index = int(len(df) * 0.8)

X_train = X.iloc[:split_index]
X_test = X.iloc[split_index:]

y_train = y.iloc[:split_index]
y_test = y.iloc[split_index:]

# 5. Train Linear Regression
model = LinearRegression()
model.fit(X_train, y_train)

# 6. Evaluate the model
predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)

print("Model training completed!")
print("Mean Absolute Error:", round(mae, 2))

# 7. Predict the next 7 days
future_dates = pd.date_range(
    start=df["sales_date"].max() + pd.Timedelta(days=1),
    periods=7,
    freq="D"
)

future = pd.DataFrame({
    "sales_date": future_dates
})

future["day_number"] = (
    future["sales_date"] - start_date
).dt.days

future["day_of_week"] = future["sales_date"].dt.day_of_week
future["month"] = future["sales_date"].dt.month

future["is_weekend"] = (
    future["day_of_week"] >= 5
).astype(int)

future["predicted_revenue"] = model.predict(
    future[features]
).clip(min=0)

# 8. Save predictions and model
future.to_csv(
    "data/processed/sales_predictions.csv",
    index=False
)

joblib.dump(
    model,
    "ml/sales_prediction_model.pkl"
)

print("\nNext 7 days sales forecast:")
print(future[["sales_date", "predicted_revenue"]])
