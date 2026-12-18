"""Unit tests for the transform step. Run from the project folder: python -m pytest"""
import pandas as pd

from src.transform import parse_dates, parse_prices, transform


def make_row(**overrides) -> dict:
    row = {
        "order_id": "ORD00001",
        "order_date": "2025-03-14",
        "customer_id": "CUST0001",
        "product_name": "Denim Jeans",
        "category": "Clothing",
        "city": "Guntur",
        "quantity": "2",
        "unit_price": "1199",
        "payment_method": "UPI",
    }
    row.update(overrides)
    return row


def run(rows: list[dict]):
    return transform(pd.DataFrame(rows, dtype=str))


def test_parse_dates_accepts_both_formats_and_rejects_bad_values():
    result = parse_dates(pd.Series(["2025-03-14", "14/03/2025", "N/A", "31/02/2025"]))
    assert result.iloc[0] == pd.Timestamp("2025-03-14")
    assert result.iloc[1] == pd.Timestamp("2025-03-14")
    assert result.iloc[2:].isna().all()


def test_parse_prices_handles_rupee_text():
    result = parse_prices(pd.Series(["Rs. 1,299", "649", "abc"]))
    assert result.iloc[0] == 1299
    assert result.iloc[1] == 649
    assert pd.isna(result.iloc[2])


def test_duplicates_are_removed():
    clean, _, stats = run([make_row(), make_row(), make_row(quantity="5")])
    assert len(clean) == 1
    assert stats["exact_duplicates_removed"] == 1
    assert stats["duplicate_order_ids_removed"] == 1


def test_text_is_standardized():
    clean, _, _ = run([
        make_row(order_id="ORD1", city="  VIJAYAWADA ", payment_method="upi"),
        make_row(order_id="ORD2", city="", payment_method="net banking"),
    ])
    assert clean["city"].tolist() == ["Vijayawada", "Unknown"]
    assert clean["payment_method"].tolist() == ["UPI", "Net Banking"]


def test_invalid_rows_are_rejected_with_reasons():
    clean, rejected, stats = run([
        make_row(order_id="ORD1"),
        make_row(order_id="ORD2", quantity="-1"),
        make_row(order_id="ORD3", unit_price="", order_date="unknown"),
    ])
    assert clean["order_id"].tolist() == ["ORD1"]
    assert stats["rejected_rows"] == 2
    reasons = dict(zip(rejected["order_id"], rejected["rejection_reason"]))
    assert reasons["ORD2"] == "invalid_quantity"
    assert reasons["ORD3"] == "invalid_date;invalid_price"


def test_total_amount_and_month_are_calculated():
    clean, _, _ = run([make_row(quantity="3", unit_price="Rs. 1,199", order_date="05/07/2025")])
    assert clean.loc[0, "total_amount"] == 3597
    assert clean.loc[0, "order_month"] == "2025-07"
