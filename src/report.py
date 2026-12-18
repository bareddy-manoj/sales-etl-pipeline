"""Run the analytical SQL queries in sql/reports.sql and print the results.

Run from the project folder, after the pipeline:
    python -m src.report
"""
import re
import sqlite3
from contextlib import closing

import pandas as pd

from src import config


def read_queries(sql_text: str) -> list[tuple[str, str]]:
    """Split the reports file into (name, query) pairs using lines that start with '-- name:'."""
    queries = []
    for block in re.split(r"^-- name:", sql_text, flags=re.MULTILINE)[1:]:
        name, _, query = block.partition("\n")
        queries.append((name.strip(), query.strip()))
    return queries


def main() -> None:
    if not config.DATABASE_FILE.exists():
        raise SystemExit("Database not found. Run 'python -m src.pipeline' first.")

    queries = read_queries(config.REPORTS_FILE.read_text(encoding="utf-8"))
    with closing(sqlite3.connect(config.DATABASE_FILE)) as conn:
        for name, query in queries:
            result = pd.read_sql_query(query, conn)
            print(f"\n=== {name} ===")
            print(result.to_string(index=False))


if __name__ == "__main__":
    main()
