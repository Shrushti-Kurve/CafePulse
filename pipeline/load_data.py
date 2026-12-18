
import pandas as pd
from sqlalchemy import text

from database.connection import engine

DATA_PATH = "data/processed/"

tables = {
    "customers": "customers.csv",
    "menu": "menu.csv",
    "orders": "orders.csv",
    "order_items": "order_items.csv"
}


def load_data():

    with engine.begin() as connection:

        for table_name, file_name in tables.items():

            df = pd.read_csv(DATA_PATH + file_name)

            columns = list(df.columns)

            column_names = ", ".join(
                f"`{column}`" for column in columns
            )

            placeholders = ", ".join(
                f":{column}" for column in columns
            )

            query = text(
                f"""
                INSERT IGNORE INTO `{table_name}`
                ({column_names})
                VALUES ({placeholders})
                """
            )

            records = df.to_dict(orient="records")

            result = connection.execute(query, records)

            print(
                f"{result.rowcount} new rows inserted into {table_name}"
            )

    print("Incremental loading completed!")


if __name__ == "__main__":
    load_data()
