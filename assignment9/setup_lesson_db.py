import sqlite3
import csv
from pathlib import Path

#set up file paths
project_folder = Path(__file__).resolve().parent.parent
db_path = project_folder / "db" / "lesson.db"
products_path = project_folder / "csv" / "products.csv"
line_items_path = project_folder / "csv" / "line_items.csv"

#connect to the database
with sqlite3.connect(db_path) as conn:
    cursor = conn.cursor()

    #remove old versions of the line_items table if they exist
    cursor.execute("DROP TABLE IF EXISTS line_items")
    cursor.execute("DROP TABLE IF EXISTS products")

    #create the products table
    cursor.execute("""
        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT NOT NULL,
            price REAL NOT NULL
        )
    """)

    #create the line_items table
    cursor.execute("""
        CREATE TABLE line_items (
            line_item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """)

    #import products data from CSV
    with open(products_path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        products = [
            (row["product_id"], row["product_name"], row["price"]) 
            for row in reader
        ]

    cursor.executemany("""
        INSERT INTO products 
        (product_id, product_name, price)
        VALUES (?, ?, ?)
    """, products)

    #import line_items data from CSV
    with open(line_items_path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        line_items = [
            (
                row["line_item_id"],
                row["order_id"],
                row["product_id"],
                row["quantity"]
            )
            for row in reader
        ]
        
    cursor.executemany("""
        INSERT INTO line_items 
        (line_item_id, order_id, product_id, quantity)
        VALUES (?, ?, ?, ?)
    """, line_items)

    conn.commit()

    print(f"Imported {len(products)} products.")
    print(f"Imported {len(line_items)} line items.")