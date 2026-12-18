"""Extract step: read the raw CSV export and check it has the expected columns."""
from pathlib import Path

import pandas as pd

EXPECTED_COLUMNS = [
    "order_id", "order_date", "customer_id", "product_name", "category",
    "city", "quantity", "unit_price", "payment_method",
]


def extract(csv_path: Path) -> pd.DataFrame:
    if not csv_path.exists():
        raise FileNotFoundError(
            f"{csv_path} not found. Run 'python scripts/generate_sample_data.py' first."
        )

    # Read every column as text: the raw data is messy, so types are fixed in transform.
    df = pd.read_csv(csv_path, dtype=str)

    missing = [col for col in EXPECTED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Raw file is missing columns: {missing}")

    return df[EXPECTED_COLUMNS]
