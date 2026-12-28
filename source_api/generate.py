"""Generate the true business data: the answer key for the whole project."""

import argparse
import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

START = datetime(2025, 1, 1)  # fixed, so the data never depends on today
TRUTH_DIR = Path(__file__).resolve().parents[1] / "truth"

FIRST_NAMES = ["Aman", "Jansty", "Jason", "Navaneeth", "Nixon", "Shashank", "Thushitha", "Vanditha"]
LAST_NAMES = ["Sharma", "Nair", "Patel", "Iyer", "Khan", "Das", "Menon", "Gupta"]
CITIES = ["Mumbai", "Delhi", "Bengaluru", "Chennai", "Kochi", "Pune"]
CATEGORIES = ["books", "electronics", "home", "toys", "grocery"]
STATUSES = ["placed", "shipped", "delivered", "cancelled"]
METHODS = ["card", "upi", "netbanking", "cod"]


def build(seed: int = 42) -> dict[str, pd.DataFrame]:
    rng = random.Random(seed)

    customers = []
    for customer_id in range(1, 201):
        first, last = rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)
        customers.append(
            {
                "customer_id": customer_id,
                "name": f"{first} {last}",
                "email": f"{first}.{last}.{customer_id}@example.com".lower(),
                "city": rng.choice(CITIES),
                "created_at": START - timedelta(days=rng.randint(1, 365)),
            }
        )

    products = [
        {
            "product_id": product_id,
            "name": f"Product {product_id:02d}",
            "category": rng.choice(CATEGORIES),
            "unit_price": rng.randint(5_000, 500_000) / 100,  # rupees
        }
        for product_id in range(1, 51)
    ]

    orders, order_items, payments = [], [], []
    for order_id in range(1, 2001):
        ordered_at = START + timedelta(minutes=rng.randrange(365 * 24 * 60))
        status = rng.choices(STATUSES, weights=[10, 20, 60, 10])[0]
        orders.append(
            {
                "order_id": order_id,
                "customer_id": rng.randint(1, 200),
                "status": status,
                "ordered_at": ordered_at,
            }
        )

        total_paise = 0  # whole numbers add up exactly
        for product in rng.sample(products, rng.randint(1, 4)):
            quantity = rng.randint(1, 3)
            total_paise += quantity * round(product["unit_price"] * 100)
            order_items.append(
                {
                    "order_item_id": len(order_items) + 1,
                    "order_id": order_id,
                    "product_id": product["product_id"],
                    "quantity": quantity,
                    "unit_price": product["unit_price"],
                }
            )

        if status != "cancelled" or rng.random() < 0.5:
            payments.append(
                {
                    "payment_id": len(payments) + 1,
                    "order_id": order_id,
                    "amount": total_paise / 100,
                    "method": rng.choice(METHODS),
                    "paid_at": ordered_at + timedelta(minutes=rng.randint(1, 60)),
                }
            )

    tables = {
        "customers": customers,
        "products": products,
        "orders": orders,
        "order_items": order_items,
        "payments": payments,
    }
    return {name: pd.DataFrame(rows) for name, rows in tables.items()}


def write(seed: int = 42, out_dir: Path = TRUTH_DIR) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, table in build(seed).items():
        table.to_parquet(out_dir / f"{name}.parquet", index=False)
        print(f"{name}: {len(table)} rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    write(parser.parse_args().seed)
