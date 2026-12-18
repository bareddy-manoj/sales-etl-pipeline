# Retail Sales ETL Pipeline

A batch ETL (Extract, Transform, Load) pipeline that takes a messy retail sales CSV export, cleans and validates it with Python and Pandas, loads it into a SQLite star schema, and answers business questions with SQL.

```
sales_raw.csv ──► Extract ──► Transform (Pandas) ──► Load ──► SQLite star schema ──► SQL reports
                                  │
                                  └──► rejected_rows.csv (with rejection reasons)
```

## Tech stack

- **Python**: pipeline code, logging
- **Pandas**: data cleaning, validation and transformation
- **SQLite**: data warehouse (star schema)
- **SQL**: joins, aggregations, CTEs and window functions
- **pytest**: unit tests for the transformation logic

## The data

`scripts/generate_sample_data.py` creates a **synthetic** sales export (fixed random seed, so the file is the same every run) for a retail store with branches in 8 Andhra Pradesh cities. It deliberately contains common data quality problems:

| Problem | Example |
|---|---|
| Exact duplicate rows | the same order exported twice |
| Mixed date formats | `2025-03-14` and `14/03/2025`, plus unreadable dates like `N/A` |
| Inconsistent text | `  VIJAYAWADA `, `guntur`, `upi` |
| Prices stored as text | `Rs. 1,299` |
| Missing or invalid values | empty city, empty price, quantity `0` or `-1` |

## What the pipeline does

1. **Extract**: reads the CSV as text and checks all expected columns exist.
2. **Transform**:
   - removes exact duplicate rows and repeated order IDs
   - trims spaces and standardizes case for cities and payment methods
   - parses both date formats and converts `Rs. 1,299` to `1299`
   - fills missing cities with `Unknown`
   - validates every row, writing failures to `data/rejected/rejected_rows.csv` with the reason
   - adds `total_amount` and `order_month`
3. **Load**: builds `dim_product`, `dim_city` and `fact_sales` and loads them into SQLite. Tables are recreated on every run, so re-running never duplicates data, and the row count is checked after loading.
4. **Report**: `sql/reports.sql` answers questions such as monthly revenue with a running total, revenue by category, top cities, and the best-selling product per category.

## Results from a run on the sample data

| Step | Rows |
|---|---|
| Raw rows read | 5,100 |
| Exact duplicates removed | 100 |
| Rows rejected (invalid quantity, price or date) | 178 |
| Missing cities filled with `Unknown` | 129 |
| Clean rows loaded into `fact_sales` | 4,822 |

The full run takes well under a second on a laptop.

## Data model

```
dim_product (product_id, product_name, category)
        ▲
        │
fact_sales (order_id, order_date, order_month, customer_id, product_id, city_id,
            payment_method, quantity, unit_price, total_amount)
        │
        ▼
dim_city (city_id, city_name)
```

## How to run

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

python scripts/generate_sample_data.py   # create the raw CSV
python -m src.pipeline                   # run the ETL pipeline
python -m src.report                     # print the SQL reports
python -m pytest                         # run the tests
```

The pipeline writes a log to `logs/pipeline.log` and the database to `data/warehouse/sales.db`.

## Project structure

```
sales-etl-pipeline/
├── scripts/generate_sample_data.py   # creates the messy sample CSV
├── src/
│   ├── config.py                     # file paths
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   ├── pipeline.py                   # runs extract -> transform -> load
│   └── report.py                     # runs the SQL reports
├── sql/
│   ├── schema.sql                    # star schema tables
│   └── reports.sql                   # analytical queries
├── tests/test_transform.py
└── requirements.txt
```
