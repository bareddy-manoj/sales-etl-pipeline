-- Analytical queries on the sales star schema.
-- Each query starts with a "-- name:" line so src/report.py can run them one by one.

-- name: Monthly revenue with running total
SELECT
    order_month,
    COUNT(*)                                          AS orders,
    ROUND(SUM(total_amount), 2)                       AS revenue,
    ROUND(SUM(SUM(total_amount)) OVER (ORDER BY order_month), 2) AS running_total
FROM fact_sales
GROUP BY order_month
ORDER BY order_month;

-- name: Revenue by category
SELECT
    p.category,
    COUNT(*)                         AS orders,
    SUM(f.quantity)                  AS units_sold,
    ROUND(SUM(f.total_amount), 2)    AS revenue
FROM fact_sales f
JOIN dim_product p ON p.product_id = f.product_id
GROUP BY p.category
ORDER BY revenue DESC;

-- name: Top 5 cities by revenue
SELECT
    c.city_name,
    COUNT(*)                         AS orders,
    ROUND(SUM(f.total_amount), 2)    AS revenue,
    ROUND(AVG(f.total_amount), 2)    AS avg_order_value
FROM fact_sales f
JOIN dim_city c ON c.city_id = f.city_id
WHERE c.city_name <> 'Unknown'
GROUP BY c.city_name
ORDER BY revenue DESC
LIMIT 5;

-- name: Top 5 products by units sold
SELECT
    p.product_name,
    p.category,
    SUM(f.quantity)                  AS units_sold,
    ROUND(SUM(f.total_amount), 2)    AS revenue
FROM fact_sales f
JOIN dim_product p ON p.product_id = f.product_id
GROUP BY p.product_name, p.category
ORDER BY units_sold DESC
LIMIT 5;

-- name: Revenue share by payment method
SELECT
    payment_method,
    COUNT(*)                                                     AS orders,
    ROUND(SUM(total_amount), 2)                                  AS revenue,
    ROUND(100.0 * SUM(total_amount) / SUM(SUM(total_amount)) OVER (), 1) AS revenue_share_pct
FROM fact_sales
GROUP BY payment_method
ORDER BY revenue DESC;

-- name: Best-selling product in each category
WITH ranked AS (
    SELECT
        p.category,
        p.product_name,
        SUM(f.quantity) AS units_sold,
        RANK() OVER (PARTITION BY p.category ORDER BY SUM(f.quantity) DESC) AS rnk
    FROM fact_sales f
    JOIN dim_product p ON p.product_id = f.product_id
    GROUP BY p.category, p.product_name
)
SELECT category, product_name, units_sold
FROM ranked
WHERE rnk = 1
ORDER BY category;
