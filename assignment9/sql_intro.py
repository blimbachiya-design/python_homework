import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parent.parent / "db" / "magazines.db"

try: 
    with sqlite3.connect(db_path) as conn:
        print("Database connected successfully.")

        conn.execute("PRAGMA foreign_keys = 1")

        #create publishers table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS publishers (
                publisher_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL UNIQUE
            )
        """)

        #create magazines table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS magazines (
                magazine_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL UNIQUE,
                publisher_id INTEGER NOT NULL,
                FOREIGN KEY (publisher_id) REFERENCES publishers(publisher_id)
            )
        """)
        

        #create subscribers table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS subscribers (
                subscriber_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                address TEXT NOT NULL
            )
        """)
        
        #create subscriptions table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS subscriptions (
                subscription_id INTEGER PRIMARY KEY,
                subscriber_id INTEGER NOT NULL,
                magazine_id INTEGER NOT NULL,
                expiration_date TEXT NOT NULL,
                FOREIGN KEY (subscriber_id) REFERENCES subscribers(subscriber_id),
                FOREIGN KEY (magazine_id) REFERENCES magazines(magazine_id)
            )
        """)

    print("All four tables created successfully.")

except sqlite3.Error as e:
    print(f"Database error: {e}")

def add_publisher(conn, name):
    try:
        conn.execute(
            "INSERT INTO publishers (name) VALUES (?)", 
            (name,)
        )
        conn.commit()
        print(f"Publisher '{name}' added successfully.")

    except sqlite3.IntegrityError:
        print(f"Publisher '{name}' already exists.")

    except sqlite3.Error as e:
        print(f"Database error: {e}")

def add_magazine(conn, name, publisher_id):
    try:
        conn.execute(
            "INSERT INTO magazines (name, publisher_id) VALUES (?, ?)", 
            (name, publisher_id)
        )
        conn.commit()
        print(f"Magazine '{name}' added successfully.")

    except sqlite3.IntegrityError:
        print(f"Magazine '{name}' already exists or publisher does not exist.")

    except sqlite3.Error as e:
        print(f"Database error: {e}")

def add_subscriber(conn, name, address):
    try:
        existing = conn.execute(
            "SELECT * FROM subscribers WHERE name = ? AND address = ?",
            (name, address)
        ).fetchone()

        if existing:
            print(f"Subscriber '{name}' already exists.")
            return
        
        conn.execute(
            "INSERT INTO subscribers (name, address) VALUES (?, ?)", 
            (name, address)
        )
        conn.commit()
        print(f"Subscriber '{name}' added successfully.")
        

    except sqlite3.IntegrityError:
        print(f"Could not add subscriber '{name}'.")

    except sqlite3.Error as e:
        print(f"Database error: {e}")

def add_subscription(conn, subscriber_id, magazine_id, expiration_date):
    try:
        existing = conn.execute(
            """
            SELECT * FROM subscriptions 
            WHERE subscriber_id = ? 
            AND magazine_id = ?
            AND expiration_date = ?
            """,
            (subscriber_id, magazine_id, expiration_date)
        ).fetchone()

        if existing:
            print(f"Subscription for subscriber {subscriber_id} to magazine {magazine_id} already exists.")
            return

        conn.execute(
            """
            INSERT INTO subscriptions 
            (subscriber_id, magazine_id, expiration_date) 
            VALUES (?, ?, ?)
            """,
            (subscriber_id, magazine_id, expiration_date)
        )
        conn.commit()
        print(f"Subscription for subscriber {subscriber_id} added successfully.")

    except sqlite3.Error as e:
        print(f"Database error: {e}")

def get_all_subscribers(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM subscribers")
    subscribers = cursor.fetchall()

    for subscriber in subscribers:
        print(subscriber)

def get_all_magazines(conn):
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM magazines ORDER BY name"
    )
    magazines = cursor.fetchall()

    for magazine in magazines:
        print(magazine)

def get_magazines_by_publisher(conn):
    cursor = conn.execute("""
        SELECT magazines.name, publishers.name
        FROM magazines
        JOIN publishers ON magazines.publisher_id = publishers.publisher_id
        WHERE publishers.name = ?
        ORDER BY publishers.name, magazines.name
    """, ("Penguin Random House",))

    magazines = cursor.fetchall()

    for magazine in magazines:
        print(magazine)

with sqlite3.connect(db_path) as conn:
    conn.execute("PRAGMA foreign_keys = 1")

    add_publisher(conn, "Penguin Random House")
    add_publisher(conn, "HarperCollins")
    add_publisher(conn, "Simon & Schuster")

    add_magazine(conn, "National Geographic", 1)
    add_magazine(conn, "Time", 2)
    add_magazine(conn, "The New Yorker", 3)

    add_subscriber(conn, "John Doe", "123 Main St")
    add_subscriber(conn, "Jane Smith", "456 Elm St")
    add_subscriber(conn, "Alice Johnson", "789 Oak St")

    add_subscription(conn, 1, 1, "2024-12-31")
    add_subscription(conn, 2, 2, "2024-11-30")
    add_subscription(conn, 3, 1, "2024-10-31")
    add_subscription(conn, 1, 3, "2024-12-31")

    print("\nAll Subscribers:")
    get_all_subscribers(conn)

    print("\nAll Magazines (Alphabetical):")
    get_all_magazines(conn)

    print("\nMagazines by Publisher:")
    get_magazines_by_publisher(conn)
