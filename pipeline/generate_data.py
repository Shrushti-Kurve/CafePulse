
import pandas as pd
import numpy as np
import random
from pathlib import Path
from datetime import datetime, timedelta

# Make the data reproducible
random.seed(42)
np.random.seed(42)

# Save files inside data/raw
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# 1. CUSTOMER DATA
first_names = [
    "Aarav", "Ananya", "Riya", "Rahul", "Priya",
    "Ishita", "Aditya", "Neha", "Karan", "Meera",
    "Arjun", "Sana", "Aisha", "Kabir", "Diya"
]

last_names = [
    "Sharma", "Patil", "Verma", "Gupta", "Deshmukh",
    "Joshi", "Kulkarni", "Singh", "Rao", "Mehta"
]

customers = []

for customer_id in range(1, 251):
    first = random.choice(first_names)
    last = random.choice(last_names)

    customers.append({
        "customer_id": customer_id,
        "customer_name": f"{first} {last}",
        "email": f"customer{customer_id}@example.com",
        "city": random.choice([
            "Nagpur", "Pune", "Mumbai", "Nashik"
        ]),
        "signup_date": (
            datetime.now() - timedelta(days=random.randint(30, 365))
        ).date()
    })

customers_df = pd.DataFrame(customers)


# 2. MENU DATA
menu = [
    ("Espresso", "Coffee", 100, 35),
    ("Cappuccino", "Coffee", 150, 55),
    ("Latte", "Coffee", 170, 65),
    ("Americano", "Coffee", 130, 45),
    ("Cold Coffee", "Beverages", 180, 70),
    ("Iced Latte", "Beverages", 190, 75),
    ("Masala Chai", "Tea", 60, 20),
    ("Green Tea", "Tea", 80, 25),
    ("Hot Chocolate", "Beverages", 160, 60),
    ("Croissant", "Bakery", 120, 45),
    ("Chocolate Muffin", "Bakery", 100, 35),
    ("Blueberry Muffin", "Bakery", 130, 50),
    ("Veg Sandwich", "Food", 150, 60),
    ("Paneer Wrap", "Food", 190, 80),
    ("Cheese Garlic Bread", "Food", 170, 65)
]

menu_df = pd.DataFrame(
    menu,
    columns=["product_name", "category", "price", "cost"]
)

menu_df.insert(
    0, "product_id", range(1, len(menu_df) + 1)
)


# 3. ORDER DATA
orders = []
order_items = []

start_date = datetime.now() - timedelta(days=180)

# Popularity weights for menu items
product_weights = [
    8, 10, 9, 5, 8, 7, 6, 3, 5, 7,
    6, 4, 8, 6, 5
]

for order_id in range(1, 3001):

    customer_id = random.randint(1, 250)

    order_date = start_date + timedelta(
        days=random.randint(0, 179),
        hours=random.choices(
            [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21],
            weights=[2, 3, 5, 7, 9, 8, 6, 5, 5, 7, 9, 10, 8, 4]
        )[0],
        minutes=random.randint(0, 59)
    )

    orders.append({
        "order_id": order_id,
        "customer_id": customer_id,
        "order_datetime": order_date,
        "payment_method": random.choice([
            "UPI", "Card", "Cash"
        ]),
        "order_type": random.choice([
            "Dine-in", "Takeaway", "Delivery"
        ])
    })

    # Each order can contain 1 to 4 products
    number_of_items = random.randint(1, 4)

    selected_products = np.random.choice(
        menu_df["product_id"],
        size=number_of_items,
        replace=False,
        p=np.array(product_weights) / sum(product_weights)
    )

    for product_id in selected_products:

        product = menu_df.loc[
            menu_df["product_id"] == product_id
        ].iloc[0]

        order_items.append({
            "order_item_id": len(order_items) + 1,
            "order_id": order_id,
            "product_id": int(product_id),
            "quantity": random.randint(1, 3),
            "unit_price": int(product["price"])
        })


# Convert to DataFrames
orders_df = pd.DataFrame(orders)
order_items_df = pd.DataFrame(order_items)


# 4. SAVE ALL CSV FILES
customers_df.to_csv(
    OUTPUT_DIR / "customers.csv", index=False
)

menu_df.to_csv(
    OUTPUT_DIR / "menu.csv", index=False
)

orders_df.to_csv(
    OUTPUT_DIR / "orders.csv", index=False
)

order_items_df.to_csv(
    OUTPUT_DIR / "order_items.csv", index=False
)


print("CaféPulse data generated successfully!")
print("Customers:", len(customers_df))
print("Menu items:", len(menu_df))
print("Orders:", len(orders_df))
print("Order details:", len(order_items_df))
print("Files saved in:", OUTPUT_DIR)
