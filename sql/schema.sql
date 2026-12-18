-- Star schema for sales analytics.
-- Tables are dropped and recreated on every run (full refresh).

DROP TABLE IF EXISTS fact_sales;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_city;

CREATE TABLE dim_product (
    product_id   INTEGER PRIMARY KEY,
    product_name TEXT    NOT NULL UNIQUE,
    category     TEXT    NOT NULL
);

CREATE TABLE dim_city (
    city_id   INTEGER PRIMARY KEY,
    city_name TEXT    NOT NULL UNIQUE
);

CREATE TABLE fact_sales (
    order_id       TEXT    PRIMARY KEY,
    order_date     TEXT    NOT NULL,          -- YYYY-MM-DD
    order_month    TEXT    NOT NULL,          -- YYYY-MM
    customer_id    TEXT    NOT NULL,
    product_id     INTEGER NOT NULL REFERENCES dim_product (product_id),
    city_id        INTEGER NOT NULL REFERENCES dim_city (city_id),
    payment_method TEXT    NOT NULL,
    quantity       INTEGER NOT NULL CHECK (quantity > 0),
    unit_price     REAL    NOT NULL CHECK (unit_price > 0),
    total_amount   REAL    NOT NULL
);

CREATE INDEX idx_fact_sales_month   ON fact_sales (order_month);
CREATE INDEX idx_fact_sales_product ON fact_sales (product_id);
CREATE INDEX idx_fact_sales_city    ON fact_sales (city_id);
