
import pandas as pd
from pathlib import Path

RAW = Path("data/raw")

orders_path = RAW / "orders.csv"
items_path = RAW / "order_items.csv"
customers_path = RAW / "customers.csv"
menu_path = RAW / "menu.csv"

orders = pd.read_csv(orders_path)
items = pd.read_csv(items_path)
customers = pd.read_csv(customers_path)
menu = pd.read_csv(menu_path)

# Generate new unique IDs
new_order_id = int(orders["order_id"].max()) + 1
new_item_id = int(items["order_item_id"].max()) + 1

# Use an existing customer and product
customer_id = int(customers.iloc[0]["customer_id"])
product = menu.iloc[0]

quantity = 2
unit_price = float(product["price"])

new_order = {
    "order_id": new_order_id,
    "customer_id": customer_id,
    "order_datetime": pd.Timestamp.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    ),
    "payment_method": "UPI",
    "order_type": "Takeaway"
}

new_item = {
    "order_item_id": new_item_id,
    "order_id": new_order_id,
    "product_id": int(product["product_id"]),
    "quantity": quantity,
    "unit_price": unit_price,
    "revenue": quantity * unit_price
}

orders = pd.concat(
    [orders, pd.DataFrame([new_order])],
    ignore_index=True
)

items = pd.concat(
    [items, pd.DataFrame([new_item])],
    ignore_index=True
)

orders.to_csv(orders_path, index=False)
items.to_csv(items_path, index=False)

print("New café order generated!")
print("Order ID:", new_order_id)
print("Customer ID:", customer_id)
print("Product:", product["product_name"])
print("Revenue:", quantity * unit_price)
