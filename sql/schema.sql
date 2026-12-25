-- Star schema: one fact table and three dimension tables, built from the raw orders.
CREATE TABLE dim_region (region_id INTEGER PRIMARY KEY, region TEXT UNIQUE);
INSERT INTO dim_region (region) SELECT DISTINCT region FROM raw_sales ORDER BY region;

CREATE TABLE dim_product (product_id INTEGER PRIMARY KEY, product TEXT UNIQUE, category TEXT);
INSERT INTO dim_product (product, category) SELECT DISTINCT product, category FROM raw_sales ORDER BY product;

CREATE TABLE dim_date AS
SELECT DISTINCT order_date,
       substr(order_date, 1, 7) AS month,
       'Q' || ((CAST(substr(order_date, 6, 2) AS INTEGER) + 2) / 3) AS quarter
FROM raw_sales;

CREATE TABLE fact_sales AS
SELECT s.order_id, s.order_date, r.region_id, p.product_id, s.quantity,
       s.quantity * s.unit_price AS revenue,
       s.quantity * (s.unit_price - s.unit_cost) AS profit
FROM raw_sales s
JOIN dim_region r ON r.region = s.region
JOIN dim_product p ON p.product = s.product;

CREATE VIEW sales_view AS
SELECT f.order_id, f.order_date, d.month, d.quarter, r.region, p.product, p.category,
       f.quantity, f.revenue, f.profit
FROM fact_sales f
JOIN dim_date d USING (order_date)
JOIN dim_region r USING (region_id)
JOIN dim_product p USING (product_id);
