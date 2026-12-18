
import pandas as pd
from pathlib import Path

# Locate project folders
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# Read raw CSV files
customers = pd.read_csv(RAW_DIR / "customers.csv")
menu = pd.read_csv(RAW_DIR / "menu.csv")
orders = pd.read_csv(RAW_DIR / "orders.csv")
order_items = pd.read_csv(RAW_DIR / "order_items.csv")

print("RAW DATA SUMMARY")
print("----------------")

for name, df in {
    "Customers": customers,
    "Menu": menu,
    "Orders": orders,
    "Order Items": order_items
}.items():
    print(f"\n{name}")
    print("Rows and columns:", df.shape)
    print("Missing values:\n", df.isnull().sum())
    print("Duplicate rows:", df.duplicated().sum())


# 1. Remove duplicate records using unique IDs
customers = customers.drop_duplicates(
    subset=["customer_id"]
)

menu = menu.drop_duplicates(
    subset=["product_id"]
)

orders = orders.drop_duplicates(
    subset=["order_id"]
)

order_items = order_items.drop_duplicates(
    subset=["order_item_id"]
)


# 2. Handle missing mandatory values
customers = customers.dropna(
    subset=["customer_id", "customer_name", "email"]
)

menu = menu.dropna(
    subset=["product_id", "product_name", "price"]
)

orders = orders.dropna(
    subset=["order_id", "customer_id", "order_datetime"]
)

order_items = order_items.dropna(
    subset=[
        "order_item_id",
        "order_id",
        "product_id",
        "quantity",
        "unit_price"
    ]
)


# 3. Correct data types
orders["order_datetime"] = pd.to_datetime(
    orders["order_datetime"],
    errors="coerce"
)

customers["customer_id"] = customers[
    "customer_id"
].astype(int)

menu["product_id"] = menu[
    "product_id"
].astype(int)


# Remove rows with invalid dates
orders = orders.dropna(subset=["order_datetime"])


# 4. Validate numerical values
menu = menu[
    (menu["price"] > 0) &
    (menu["cost"] >= 0)
]

order_items = order_items[
    (order_items["quantity"] > 0) &
    (order_items["unit_price"] > 0)
]


# 5. Check foreign key relationships
# Every order must belong to an existing customer
orders = orders[
    orders["customer_id"].isin(customers["customer_id"])
]

# Every order item must belong to an existing order
order_items = order_items[
    order_items["order_id"].isin(orders["order_id"])
]

# Every order item must reference an existing product
order_items = order_items[
    order_items["product_id"].isin(menu["product_id"])
]


# 6. Create calculated revenue
order_items["revenue"] = (
    order_items["quantity"] *
    order_items["unit_price"]
)


# 7. Save cleaned data
customers.to_csv(
    PROCESSED_DIR / "customers.csv", index=False
)

menu.to_csv(
    PROCESSED_DIR / "menu.csv", index=False
)

orders.to_csv(
    PROCESSED_DIR / "orders.csv", index=False
)

order_items.to_csv(
    PROCESSED_DIR / "order_items.csv", index=False
)


print("\nCLEANING COMPLETED!")
print("Customers:", len(customers))
print("Menu:", len(menu))
print("Orders:", len(orders))
print("Order items:", len(order_items))
print("Total revenue:", order_items["revenue"].sum())
print("Cleaned files saved in:", PROCESSED_DIR)
