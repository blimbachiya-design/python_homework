import sqlite3

#connect to the assignment 10 database
from pathlib import Path

db_path = Path(__file__).resolve().parent.parent / "db" / "lesson.db"
conn = sqlite3.connect(db_path)
conn.execute("PRAGMA foreign_keys = 1")

#task1 complex JOINs with aggregation (calculating total price of each of the first five orders)
query = """
SELECT 
    orders.order_id,
    ROUND(SUM(products.price * line_items.quantity), 2) AS total_price
FROM orders
JOIN line_items
    ON orders.order_id = line_items.order_id
JOIN products
    ON line_items.product_id = products.product_id
GROUP BY orders.order_id
ORDER BY orders.order_id
LIMIT 5;
"""

cursor = conn.execute(query)

for row in cursor.fetchall():
    print(row)

#task2 understanding subqueries by calculating the average order total for each customer
print("\nTask 2: Average order total for each customer")

query2 = """
SELECT
    customers.customer_name,
    ROUND(AVG(order_totals.total_price), 2) AS average_total_price
FROM customers
LEFT JOIN (
    SELECT
        orders.customer_id AS customer_id_b,
        SUM(products.price * line_items.quantity) AS total_price
    FROM orders
    JOIN line_items
        ON orders.order_id = line_items.order_id
    JOIN products
        ON line_items.product_id = products.product_id
    GROUP BY orders.order_id, orders.customer_id
) AS order_totals
    ON customers.customer_id = order_totals.customer_id_b
GROUP BY customers.customer_id;
"""

cursor = conn.execute(query2)

for row in cursor.fetchall():
    print(row)

#task3 insert transaction based on data by creating an order for Perez and Sons with 10 of each of the five least expensive products

print("\nTask 3: Creating a new order for Perez and Sons")

order_id = None 

try:

    #look up the customer ID for Perez and Sons
    customer_result = conn.execute("""
        SELECT customer_id
        FROM customers
        WHERE customer_name = 'Perez and Sons'
    """).fetchone()

    if customer_result is None:
        raise ValueError("Customer 'Perez and Sons' was not found.")

    customer_id = customer_result[0]

    #look up the employee ID for Miranda Harris
    employee_result = conn.execute("""
        SELECT employee_id
        FROM employees
        WHERE first_name = 'Miranda'
            AND last_name = 'Harris'
    """).fetchone()

    if employee_result is None:
        raise ValueError("Employee Miranda Harris was not found.")
    
    employee_id = employee_result[0]
    

    #look up the five least expensive products
    cheapest_products = conn.execute("""
        SELECT product_id
        FROM products
        ORDER BY price
        LIMIT 5
    """).fetchall()

    if len(cheapest_products) < 5:
        raise ValueError("Fewer than five products were found.")

    product_ids = [row[0] for row in cheapest_products]
    
    #check whether today's order has already been created
    existing_order = conn.execute("""
        SELECT order_id
        FROM orders
        WHERE customer_id = ?
            AND employee_id = ?
            AND date = DATE('now')
    """, (customer_id, employee_id)).fetchone()

    #check whether an order already exists
    if existing_order:
        order_id = existing_order[0]
        print(f"Today's order already exists. Order ID: {order_id}")

    else:
        #begin transaction
        conn.execute("BEGIN")

        #insert the new order
        cursor = conn.execute("""
            INSERT INTO orders (customer_id, employee_id, date)
            VALUES (?, ?, DATE('now'))
        """, (customer_id, employee_id))

        #get the automatically generated order ID
        order_id = cursor.lastrowid

        #insert 10 of each of the five least expensive products
        line_items = [
            (order_id, product_id, 10)
            for product_id in product_ids
        ]

        conn.executemany("""
            INSERT INTO line_items (order_id, product_id, quantity)
            VALUES (?, ?, ?)
        """, line_items)

        #commit transaction
        conn.commit()

        print(f"New order created successfully! Order ID: {order_id}")
except Exception as e:
    conn.rollback()
    print(f"Transaction failed: {e}")

#display the new order's line items
if order_id is not None:
    query3 = """
    SELECT
        line_items.line_item_id,
        line_items.quantity,
        products.product_name
    FROM line_items
    JOIN products
        ON line_items.product_id = products.product_id
    WHERE line_items.order_id = ?
    """

    cursor = conn.execute(query3, (order_id,))

    for row in cursor.fetchall():
        print(row)
else:
    print("No order was created. Skipping line item display.")

#task4 aggregation with HAVING (find employees associated with more than five orders)

print("\nTask 4: Employees with more than five orders")

query4 = """
SELECT
    employees.employee_id,
    employees.first_name,
    employees.last_name,
    COUNT(orders.order_id) AS order_count
FROM employees
JOIN orders
    ON employees.employee_id = orders.employee_id
GROUP BY employees.employee_id
HAVING COUNT(orders.order_id) > 5;
"""

cursor = conn.execute(query4)

for row in cursor.fetchall():
    print(row)
conn.close()