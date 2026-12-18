
import pandas as pd
import joblib

from sqlalchemy import text
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

from database.connection import engine

# 1. Fetch customer purchase information from MySQL
query = text("""
    SELECT
        c.customer_id,
        c.customer_name,
        COUNT(DISTINCT o.order_id) AS frequency,
        SUM(oi.revenue) AS monetary,
        SUM(oi.quantity) AS total_items,
        DATEDIFF(
            (SELECT MAX(order_datetime) FROM orders),
            MAX(o.order_datetime)
        ) AS recency
    FROM customers c
    JOIN orders o
        ON c.customer_id = o.customer_id
    JOIN order_items oi
        ON o.order_id = oi.order_id
    GROUP BY c.customer_id, c.customer_name
""")

df = pd.read_sql(query, engine)

# 2. Select machine learning features
features = [
    "recency",
    "frequency",
    "monetary",
    "total_items"
]

X = df[features]

# 3. Scale the features
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 4. Apply K-Means clustering
model = KMeans(
    n_clusters=4,
    random_state=42,
    n_init=10
)

df["cluster"] = model.fit_predict(X_scaled)

# 5. Save customer segments
df.to_csv(
    "data/processed/customer_segments.csv",
    index=False
)

# 6. Save model and scaler
joblib.dump(
    {"model": model, "scaler": scaler, "features": features},
    "ml/customer_segmentation.pkl"
)

print("Customer segmentation completed!")
print(df[["customer_id", "customer_name", "cluster"]].head())
print("\nCluster summary:")
print(df.groupby("cluster")[features].mean())
