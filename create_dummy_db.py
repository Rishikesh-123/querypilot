"""
Text-to-SQL Agent — dummy e-commerce database

Creates ecommerce.db with four tables:
    customers, products, orders, order_items

Run:
    python create_dummy_db.py

LangChain / SQLite connection string:
    sqlite:///ecommerce.db

Sample questions this supports:
    - Which five products generated the highest revenue?
    - Which products have fewer than five units in stock?
    - Which product category generated the most revenue?
"""

import sqlite3

CUSTOMERS = [
    (1, "Aarav Shah", "aarav@example.com", "New York", "2025-01-12"),
    (2, "Maya Patel", "maya@example.com", "Chicago", "2025-02-03"),
    (3, "Jordan Lee", "jordan@example.com", "Seattle", "2025-03-18"),
    (4, "Sofia Garcia", "sofia@example.com", "Austin", "2025-04-09"),
    (5, "Liam Johnson", "liam@example.com", "Denver", "2025-05-21"),
    (6, "Priya Nair", "priya@example.com", "Boston", "2025-06-14"),
]

# id, name, category, price, stock_quantity
PRODUCTS = [
    (1, "Laptop Pro 14", "Electronics", 1299.99, 12),
    (2, "Wireless Headphones", "Electronics", 199.99, 4),
    (3, "Smartphone X", "Electronics", 899.99, 8),
    (4, "Mechanical Keyboard", "Accessories", 129.99, 25),
    (5, "Wireless Mouse", "Accessories", 49.99, 3),
    (6, "27-inch Monitor", "Electronics", 349.99, 6),
    (7, "Office Chair", "Furniture", 299.99, 10),
    (8, "Standing Desk", "Furniture", 549.99, 2),
    (9, "USB-C Hub", "Accessories", 79.99, 40),
    (10, "Webcam HD", "Accessories", 89.99, 15),
    (11, "Tablet Air", "Electronics", 649.99, 5),
    (12, "Desk Lamp", "Furniture", 59.99, 30),
]

# id, customer_id, order_date, status
ORDERS = [
    (1, 1, "2026-11-02", "Delivered"),
    (2, 2, "2026-11-05", "Delivered"),
    (3, 3, "2026-11-09", "Delivered"),
    (4, 4, "2026-11-14", "Delivered"),
    (5, 5, "2026-11-20", "Shipped"),
    (6, 6, "2026-11-25", "Delivered"),
    (7, 1, "2026-12-01", "Delivered"),
    (8, 3, "2026-12-04", "Shipped"),
    (9, 2, "2026-12-08", "Delivered"),
    (10, 5, "2026-12-12", "Pending"),
]

# id, order_id, product_id, quantity, unit_price
ORDER_ITEMS = [
    (1, 1, 1, 1, 1299.99),
    (2, 1, 4, 1, 129.99),
    (3, 2, 3, 1, 899.99),
    (4, 2, 2, 2, 199.99),
    (5, 3, 6, 2, 349.99),
    (6, 3, 5, 2, 49.99),
    (7, 4, 8, 1, 549.99),
    (8, 4, 7, 1, 299.99),
    (9, 5, 11, 1, 649.99),
    (10, 5, 10, 1, 89.99),
    (11, 6, 2, 3, 199.99),
    (12, 6, 9, 2, 79.99),
    (13, 7, 1, 1, 1299.99),
    (14, 7, 6, 1, 349.99),
    (15, 8, 3, 1, 899.99),
    (16, 8, 9, 3, 79.99),
    (17, 9, 7, 2, 299.99),
    (18, 9, 12, 2, 59.99),
    (19, 10, 4, 2, 129.99),
    (20, 10, 5, 1, 49.99),
]


def main() -> None:
    con = sqlite3.connect("ecommerce.db")
    cur = con.cursor()
    cur.execute("PRAGMA foreign_keys = ON")

    for table in ("order_items", "orders", "products", "customers"):
        cur.execute(f"DROP TABLE IF EXISTS {table}")

    cur.executescript(
        """
        CREATE TABLE customers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            city TEXT,
            signup_date TEXT
        );

        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            stock_quantity INTEGER NOT NULL
        );

        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        );

        CREATE TABLE order_items (
            id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        );
        """
    )

    cur.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?)", CUSTOMERS)
    cur.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?)", PRODUCTS)
    cur.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", ORDERS)
    cur.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?, ?)", ORDER_ITEMS)
    con.commit()

    print("Created ecommerce.db")
    for table in ("customers", "products", "orders", "order_items"):
        count = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table}: {count} rows")
    print("Connection string: sqlite:///ecommerce.db")

    con.close()


if __name__ == "__main__":
    main()
