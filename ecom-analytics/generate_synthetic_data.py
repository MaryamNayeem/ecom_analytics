import csv
import random
from datetime import datetime, timedelta
from pathlib import Path


random.seed(42)
DATA_DIR = Path(".")


def random_date(start_date: datetime, end_date: datetime) -> datetime:
    delta = end_date - start_date
    random_seconds = random.randint(0, int(delta.total_seconds()))
    return start_date + timedelta(seconds=random_seconds)


def unique_email(name: str, existing: set[str]) -> str:
    base = name.lower().replace(" ", ".")
    suffix = random.randint(100, 999)
    email = f"{base}{suffix}@example.com"
    while email in existing:
        suffix = random.randint(100, 999)
        email = f"{base}{suffix}@example.com"
    existing.add(email)
    return email


def generate_customers(count: int) -> list[dict]:
    first_names = [
        "Olivia",
        "Liam",
        "Emma",
        "Noah",
        "Ava",
        "Sophia",
        "Isabella",
        "Mia",
        "Charlotte",
        "Amelia",
        "Evelyn",
        "Harper",
        "Luna",
        "Sofia",
        "Ella",
    ]
    last_names = [
        "Smith",
        "Johnson",
        "Williams",
        "Brown",
        "Jones",
        "Garcia",
        "Miller",
        "Davis",
        "Rodriguez",
        "Martinez",
        "Hernandez",
        "Lopez",
        "Gonzalez",
        "Wilson",
        "Anderson",
    ]

    customers = []
    emails = set()
    for idx in range(1, count + 1):
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        customers.append(
            {
                "customer_id": f"C{idx:04d}",
                "name": name,
                "email": unique_email(name, emails),
                "phone": f"+1-555-{random.randint(100, 999)}-{random.randint(1000, 9999)}",
            }
        )
    return customers


def generate_products(count: int) -> tuple[list[dict], dict[str, float]]:
    adjectives = [
        "Eco",
        "Premium",
        "Smart",
        "Classic",
        "Modern",
        "Compact",
        "Urban",
        "Deluxe",
        "Travel",
        "Essential",
    ]
    nouns = [
        "Backpack",
        "Headphones",
        "Bottle",
        "Notebook",
        "Sneakers",
        "Watch",
        "Lamp",
        "Camera",
        "Speaker",
        "Jacket",
        "Sunglasses",
    ]
    categories = [
        "Accessories",
        "Apparel",
        "Electronics",
        "Home",
        "Outdoors",
        "Travel",
    ]

    products = []
    price_lookup: dict[str, float] = {}
    for idx in range(1, count + 1):
        name = f"{random.choice(adjectives)} {random.choice(nouns)}"
        price = round(random.uniform(9.99, 499.99), 2)
        product_id = f"P{idx:04d}"
        products.append(
            {
                "product_id": product_id,
                "name": name,
                "price": f"{price:.2f}",
                "category": random.choice(categories),
            }
        )
        price_lookup[product_id] = price
    return products, price_lookup


def generate_orders(count: int, customer_ids: list[str]) -> list[dict]:
    start = datetime.now() - timedelta(days=365)
    end = datetime.now()
    orders = []
    for idx in range(1, count + 1):
        orders.append(
            {
                "order_id": f"O{idx:04d}",
                "customer_id": random.choice(customer_ids),
                "order_date": random_date(start, end).strftime("%Y-%m-%d %H:%M:%S"),
            }
        )
    return orders


def generate_order_items(
    count: int, order_ids: list[str], product_ids: list[str], price_lookup: dict[str, float]
) -> tuple[list[dict], dict[str, float]]:
    order_totals: dict[str, float] = {order_id: 0.0 for order_id in order_ids}
    order_items = []
    for idx in range(1, count + 1):
        order_id = random.choice(order_ids)
        product_id = random.choice(product_ids)
        quantity = random.choices([1, 2, 3, 4, 5, 6], weights=[30, 25, 20, 15, 7, 3], k=1)[0]
        order_items.append(
            {
                "order_item_id": f"OI{idx:04d}",
                "order_id": order_id,
                "product_id": product_id,
                "quantity": str(quantity),
            }
        )
        order_totals[order_id] += price_lookup[product_id] * quantity
    return order_items, order_totals


def generate_payments(order_ids: list[str], order_totals: dict[str, float]) -> list[dict]:
    payment_methods = ["credit_card", "paypal", "apple_pay", "google_pay", "bank_transfer"]
    method_weights = [40, 20, 15, 15, 10]
    payments = []
    for idx, order_id in enumerate(order_ids, start=1):
        subtotal = order_totals.get(order_id, 0.0)
        shipping = random.uniform(0, 15) if subtotal > 0 else 0.0
        amount = round(subtotal + shipping, 2)
        if amount == 0:
            amount = round(random.uniform(20, 50), 2)
        payments.append(
            {
                "payment_id": f"PM{idx:04d}",
                "order_id": order_id,
                "payment_method": random.choices(payment_methods, weights=method_weights, k=1)[0],
                "amount": f"{amount:.2f}",
            }
        )
    return payments


def write_csv(filename: str, fieldnames: list[str], rows: list[dict]) -> None:
    path = DATA_DIR / filename
    with path.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    customer_count = random.randint(20, 50)
    product_count = random.randint(20, 50)
    order_count = random.randint(20, 50)
    order_item_count = random.randint(max(20, order_count), 50)

    customers = generate_customers(customer_count)
    products, price_lookup = generate_products(product_count)
    orders = generate_orders(order_count, [c["customer_id"] for c in customers])
    order_items, order_totals = generate_order_items(
        order_item_count, [o["order_id"] for o in orders], [p["product_id"] for p in products], price_lookup
    )
    payments = generate_payments([o["order_id"] for o in orders], order_totals)

    write_csv("customers.csv", ["customer_id", "name", "email", "phone"], customers)
    write_csv("products.csv", ["product_id", "name", "price", "category"], products)
    write_csv("orders.csv", ["order_id", "customer_id", "order_date"], orders)
    write_csv("order_items.csv", ["order_item_id", "order_id", "product_id", "quantity"], order_items)
    write_csv("payments.csv", ["payment_id", "order_id", "payment_method", "amount"], payments)


if __name__ == "__main__":
    main()

