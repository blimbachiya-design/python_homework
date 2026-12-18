import sqlite3
import pandas as pd
from pathlib import Path

db_path = Path(__file__).resolve().parent.parent / "db" / "lesson.db"

with sqlite3.connect(db_path) as conn:
    print("Database connected successfully.")

    query = """
        SELECT
            line_items.line_item_id,
            line_items.quantity,
            products.product_id,
            products.product_name,
            products.price
        FROM line_items
        JOIN products 
        ON line_items.product_id = products.product_id
    """

    df = pd.read_sql_query(query, conn)

    print(df.head())

#calculate total price for each line item
df["total"] = df["quantity"] * df["price"]

#print the first five rows with the total column
print(df.head())

#group the data by product_id and calculate the total quantity and total price for each product
summary = df.groupby("product_id").agg(
    {
        "line_item_id": "count",
        "total": "sum",
        "product_name": "first"
    }
)

print(summary.head())

#sort the summary by product name
summary = summary.sort_values("product_name")

#export the summary to a CSV file
output_path = Path(__file__).resolve().parent / "order_summary.csv"
summary.to_csv(output_path)

print("Order summary saved successfully!")