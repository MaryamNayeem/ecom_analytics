import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns


DB_PATH = Path("ecom.db")
OUTPUT_PATH = Path("top_products.png")


def fetch_top_products(limit: int = 10) -> list[tuple[str, float]]:
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found at {DB_PATH.resolve()}. Run data_loading.py first.")

    query = """
        SELECT
            p.name AS product_name,
            SUM(oi.quantity * p.price) AS total_revenue
        FROM order_items AS oi
        JOIN products AS p ON p.product_id = oi.product_id
        GROUP BY p.product_id
        ORDER BY total_revenue DESC
        LIMIT ?
    """
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(query, (limit,)).fetchall()
    return [(row["product_name"], row["total_revenue"]) for row in rows]


def plot_top_products(limit: int = 10) -> Path:
    data = fetch_top_products(limit)
    if not data:
        raise ValueError("No order data found. Ensure order_items and products tables are populated.")

    product_names, totals = zip(*data)
    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(10, 6))
    sns.barplot(
        x=list(totals),
        y=list(product_names),
        hue=list(product_names),
        dodge=False,
        legend=False,
        palette="viridis",
    )
    plt.xlabel("Total Revenue ($)")
    plt.ylabel("Product")
    plt.title(f"Top {len(product_names)} Selling Products")
    plt.tight_layout()
    plt.savefig(OUTPUT_PATH)
    plt.close()
    return OUTPUT_PATH


def main() -> None:
    output = plot_top_products()
    print(f"Saved visualization to {output.resolve()}")


if __name__ == "__main__":
    main()

