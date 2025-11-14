import csv
import sqlite3
from pathlib import Path


DATA_DIR = Path(".")
DB_PATH = DATA_DIR / "ecom.db"


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def create_schema(conn: sqlite3.Connection) -> None:
    cursor = conn.cursor()
    cursor.executescript(
        """
        DROP TABLE IF EXISTS customer_order_counts;
        DROP TABLE IF EXISTS payments;
        DROP TABLE IF EXISTS order_items;
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS products;
        DROP TABLE IF EXISTS customers;

        CREATE TABLE customers (
            customer_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT
        );

        CREATE TABLE products (
            product_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            category TEXT
        );

        CREATE TABLE orders (
            order_id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL,
            order_date TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        );

        CREATE TABLE order_items (
            order_item_id TEXT PRIMARY KEY,
            order_id TEXT NOT NULL,
            product_id TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        );

        CREATE TABLE payments (
            payment_id TEXT PRIMARY KEY,
            order_id TEXT NOT NULL,
            payment_method TEXT NOT NULL,
            amount REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        );

        CREATE TABLE customer_order_counts (
            customer_id TEXT PRIMARY KEY,
            order_count INTEGER NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        );
        """
    )
    conn.commit()


def read_csv(filename: str) -> list[dict]:
    path = DATA_DIR / filename
    with path.open("r", newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        return list(reader)


def load_customers(conn: sqlite3.Connection) -> None:
    rows = read_csv("customers.csv")
    conn.executemany(
        """
        INSERT INTO customers (customer_id, name, email, phone)
        VALUES (:customer_id, :name, :email, :phone)
        """,
        rows,
    )


def load_products(conn: sqlite3.Connection) -> None:
    rows = read_csv("products.csv")
    for row in rows:
        row["price"] = float(row["price"])
    conn.executemany(
        """
        INSERT INTO products (product_id, name, price, category)
        VALUES (:product_id, :name, :price, :category)
        """,
        rows,
    )


def load_orders(conn: sqlite3.Connection) -> None:
    rows = read_csv("orders.csv")
    conn.executemany(
        """
        INSERT INTO orders (order_id, customer_id, order_date)
        VALUES (:order_id, :customer_id, :order_date)
        """,
        rows,
    )


def load_order_items(conn: sqlite3.Connection) -> None:
    rows = read_csv("order_items.csv")
    for row in rows:
        row["quantity"] = int(row["quantity"])
    conn.executemany(
        """
        INSERT INTO order_items (order_item_id, order_id, product_id, quantity)
        VALUES (:order_item_id, :order_id, :product_id, :quantity)
        """,
        rows,
    )


def load_payments(conn: sqlite3.Connection) -> None:
    rows = read_csv("payments.csv")
    for row in rows:
        row["amount"] = float(row["amount"])
    conn.executemany(
        """
        INSERT INTO payments (payment_id, order_id, payment_method, amount)
        VALUES (:payment_id, :order_id, :payment_method, :amount)
        """,
        rows,
    )


def refresh_customer_order_counts(conn: sqlite3.Connection) -> None:
    conn.execute("DELETE FROM customer_order_counts;")
    conn.execute(
        """
        INSERT INTO customer_order_counts (customer_id, order_count)
        SELECT c.customer_id, COUNT(o.order_id) AS order_count
        FROM customers AS c
        LEFT JOIN orders AS o ON o.customer_id = c.customer_id
        GROUP BY c.customer_id
        """
    )


def main() -> None:
    with connect() as conn:
        create_schema(conn)
        load_customers(conn)
        load_products(conn)
        load_orders(conn)
        load_order_items(conn)
        load_payments(conn)
        refresh_customer_order_counts(conn)
        conn.commit()
    print(f"Loaded data into {DB_PATH.resolve()}")


if __name__ == "__main__":
    main()

