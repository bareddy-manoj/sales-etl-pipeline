"""Transform step: clean, validate and enrich the raw sales data with Pandas.

Returns three things:
- clean rows, ready to load
- rejected rows, each with the reason it failed validation
- a dictionary of counts describing what happened
"""
import pandas as pd

PAYMENT_METHODS = {
    "upi": "UPI",
    "card": "Card",
    "cash": "Cash",
    "net banking": "Net Banking",
}
TEXT_COLUMNS = [
    "order_id", "order_date", "customer_id", "product_name", "category",
    "city", "quantity", "unit_price", "payment_method",
]


def clean_text(values: pd.Series) -> pd.Series:
    """Trim spaces and turn empty strings into missing values."""
    values = values.str.strip()
    return values.mask(values == "")


def parse_dates(values: pd.Series) -> pd.Series:
    """Accept both 2025-03-14 and 14/03/2025. Anything else becomes missing (NaT)."""
    iso = pd.to_datetime(values, format="%Y-%m-%d", errors="coerce")
    day_first = pd.to_datetime(values, format="%d/%m/%Y", errors="coerce")
    return iso.fillna(day_first)


def parse_prices(values: pd.Series) -> pd.Series:
    """Turn values like 'Rs. 1,299' or '1299' into the number 1299."""
    cleaned = (
        values.str.replace("Rs.", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
    )
    return pd.to_numeric(cleaned, errors="coerce")


def transform(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    stats = {"raw_rows": len(raw)}

    # 1. Remove duplicates: first exact copies, then repeated order IDs.
    df = raw.drop_duplicates()
    stats["exact_duplicates_removed"] = len(raw) - len(df)
    before = len(df)
    df = df.drop_duplicates(subset="order_id", keep="first")
    stats["duplicate_order_ids_removed"] = before - len(df)

    # 2. Standardize text.
    df = df.copy()
    for col in TEXT_COLUMNS:
        df[col] = clean_text(df[col])
    df["city"] = df["city"].str.title().fillna("Unknown")
    df["payment_method"] = df["payment_method"].str.lower().map(PAYMENT_METHODS).fillna("Unknown")
    stats["missing_cities_filled"] = int((df["city"] == "Unknown").sum())

    # 3. Convert to proper types.
    df["order_date"] = parse_dates(df["order_date"])
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = parse_prices(df["unit_price"])

    # 4. Validate: collect every reason a row fails.
    checks = {
        "invalid_date": df["order_date"].isna(),
        "invalid_quantity": df["quantity"].isna() | (df["quantity"] <= 0),
        "invalid_price": df["unit_price"].isna() | (df["unit_price"] <= 0),
        "missing_order_id": df["order_id"].isna(),
        "missing_product": df["product_name"].isna(),
    }
    reasons = pd.Series("", index=df.index)
    for reason, failed in checks.items():
        reasons.loc[failed] = reasons.loc[failed] + reason + ";"

    is_valid = reasons == ""
    rejected = df.loc[~is_valid].assign(rejection_reason=reasons[~is_valid].str.rstrip(";"))
    clean = df.loc[is_valid].copy()

    # 5. Enrich: add calculated columns useful for reporting.
    clean["quantity"] = clean["quantity"].astype(int)
    clean["total_amount"] = (clean["quantity"] * clean["unit_price"]).round(2)
    clean["order_month"] = clean["order_date"].dt.strftime("%Y-%m")

    stats["rejected_rows"] = len(rejected)
    stats["clean_rows"] = len(clean)
    return clean.reset_index(drop=True), rejected.reset_index(drop=True), stats
