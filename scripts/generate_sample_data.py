"""Generate a sample raw sales CSV with realistic data quality problems.

The data is synthetic (randomly generated with a fixed seed, so every run gives
the same file). It imitates an export from a retail store's billing system and
deliberately includes messy values for the pipeline to clean:

- exact duplicate rows
- dates in two formats (2025-03-14 and 14/03/2025) plus a few unreadable dates
- city names with inconsistent case and extra spaces, and some missing cities
- prices stored as text like "Rs. 1,299", and some missing prices
- missing, zero or negative quantities
- payment methods in inconsistent case ("upi", "UPI")

Run from the project folder:
    python scripts/generate_sample_data.py
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 42
NUM_ORDERS = 5000
DUPLICATE_SHARE = 0.02
OUTPUT_FILE = Path(__file__).resolve().parent.parent / "data" / "raw" / "sales_raw.csv"

# (product name, category, unit price in rupees)
PRODUCTS = [
    ("Basmati Rice 5kg", "Groceries", 649),
    ("Sunflower Oil 1L", "Groceries", 165),
    ("Toor Dal 1kg", "Groceries", 172),
    ("Green Tea 100 Bags", "Beverages", 299),
    ("Instant Coffee 200g", "Beverages", 545),
    ("Bluetooth Earphones", "Electronics", 1299),
    ("USB-C Charger 25W", "Electronics", 799),
    ("Power Bank 10000mAh", "Electronics", 1099),
    ("Cotton T-Shirt", "Clothing", 399),
    ("Denim Jeans", "Clothing", 1199),
    ("Steel Water Bottle 1L", "Home & Kitchen", 449),
    ("Non-stick Tawa", "Home & Kitchen", 899),
]
CITIES = [
    "Vijayawada", "Guntur", "Visakhapatnam", "Tirupati",
    "Kadapa", "Nellore", "Kurnool", "Rajahmundry",
]
PAYMENT_METHODS = ["UPI", "Card", "Cash", "Net Banking"]
COLUMNS = [
    "order_id", "order_date", "customer_id", "product_name", "category",
    "city", "quantity", "unit_price", "payment_method",
]


def messy_date(rng: random.Random, d: date) -> str:
    roll = rng.random()
    if roll < 0.005:
        return rng.choice(["N/A", "unknown", "31/02/2025"])
    if roll < 0.10:
        return d.strftime("%d/%m/%Y")
    return d.isoformat()


def messy_city(rng: random.Random, city: str) -> str:
    roll = rng.random()
    if roll < 0.02:
        return ""
    if roll < 0.04:
        return city.upper()
    if roll < 0.06:
        return city.lower()
    if roll < 0.08:
        return f"  {city} "
    return city


def messy_quantity(rng: random.Random) -> str:
    roll = rng.random()
    if roll < 0.01:
        return ""
    if roll < 0.02:
        return rng.choice(["0", "-1", "-2"])
    return str(rng.choices([1, 2, 3, 4, 5], weights=[50, 25, 12, 8, 5])[0])


def messy_price(rng: random.Random, price: int) -> str:
    roll = rng.random()
    if roll < 0.01:
        return ""
    if roll < 0.05:
        return f"Rs. {price:,}"
    return str(price)


def messy_payment(rng: random.Random, method: str) -> str:
    roll = rng.random()
    if roll < 0.03:
        return method.lower()
    if roll < 0.05:
        return method.upper()
    return method


def generate_rows(rng: random.Random) -> list[list[str]]:
    start = date(2025, 1, 1)
    rows = []
    for i in range(1, NUM_ORDERS + 1):
        name, category, price = rng.choice(PRODUCTS)
        order_day = start + timedelta(days=rng.randrange(365))
        rows.append([
            f"ORD{i:05d}",
            messy_date(rng, order_day),
            f"CUST{rng.randint(1, 800):04d}",
            name,
            category,
            messy_city(rng, rng.choice(CITIES)),
            messy_quantity(rng),
            messy_price(rng, price),
            messy_payment(rng, rng.choice(PAYMENT_METHODS)),
        ])

    # Add exact duplicate rows, as happens when an export runs twice.
    duplicates = rng.sample(rows, int(NUM_ORDERS * DUPLICATE_SHARE))
    rows.extend(duplicates)
    rng.shuffle(rows)
    return rows


def main() -> None:
    rng = random.Random(SEED)
    rows = generate_rows(rng)
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(COLUMNS)
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
