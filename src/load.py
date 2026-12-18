"""Load step: build a small star schema and load it into SQLite.

- dim_product: one row per product
- dim_city:    one row per city
- fact_sales:  one row per order, pointing to the dimension tables by ID

The schema file drops and recreates the tables, so every run is a full refresh
and running the pipeline twice never creates duplicate rows.
"""
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

FACT_COLUMNS = [
    "order_id", "order_date", "order_month", "customer_id", "product_id",
    "city_id", "payment_method", "quantity", "unit_price", "total_amount",
]


def build_tables(clean: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    products = (
        clean[["product_name", "category"]]
        .drop_duplicates(subset="product_name")
        .sort_values("product_name")
        .reset_index(drop=True)
    )
    products.insert(0, "product_id", products.index + 1)

    cities = pd.DataFrame({"city_name": sorted(clean["city"].unique())})
    cities.insert(0, "city_id", cities.index + 1)

    fact = (
        clean.merge(products[["product_id", "product_name"]], on="product_name")
        .merge(cities, left_on="city", right_on="city_name")
    )
    fact["order_date"] = fact["order_date"].dt.strftime("%Y-%m-%d")
    fact = fact[FACT_COLUMNS].sort_values("order_id").reset_index(drop=True)

    return products, cities, fact


def load(clean: pd.DataFrame, db_path: Path, schema_path: Path) -> dict:
    products, cities, fact = build_tables(clean)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(db_path)) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(schema_path.read_text(encoding="utf-8"))
        products.to_sql("dim_product", conn, if_exists="append", index=False)
        cities.to_sql("dim_city", conn, if_exists="append", index=False)
        fact.to_sql("fact_sales", conn, if_exists="append", index=False)
        conn.commit()

        # Check the database really holds what we loaded.
        counts = {
            table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in ("dim_product", "dim_city", "fact_sales")
        }

    if counts["fact_sales"] != len(clean):
        raise RuntimeError(
            f"Loaded {counts['fact_sales']} sales rows but expected {len(clean)}"
        )
    return counts
