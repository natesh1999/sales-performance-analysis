-- name: monthly_trend
-- Running total, 3-month moving average and month-on-month growth
WITH monthly AS (
    SELECT month, SUM(revenue) AS revenue FROM sales_view GROUP BY month
)
SELECT month, revenue,
       SUM(revenue) OVER (ORDER BY month) AS running_total,
       ROUND(AVG(revenue) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)) AS moving_avg_3m,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
             / LAG(revenue) OVER (ORDER BY month), 1) AS growth_pct
FROM monthly ORDER BY month;

-- name: top_products_by_region
-- Top 3 products by profit in each region
WITH ranked AS (
    SELECT region, product, SUM(profit) AS profit,
           ROW_NUMBER() OVER (PARTITION BY region ORDER BY SUM(profit) DESC) AS position
    FROM sales_view GROUP BY region, product
)
SELECT region, position, product, profit FROM ranked WHERE position <= 3 ORDER BY region, position;

-- name: product_pareto
-- Cumulative share of profit by product
WITH totals AS (
    SELECT product, SUM(profit) AS profit FROM sales_view GROUP BY product
)
SELECT product, profit,
       ROUND(100.0 * SUM(profit) OVER (ORDER BY profit DESC) / SUM(profit) OVER (), 1) AS cumulative_pct
FROM totals ORDER BY profit DESC;

-- name: region_by_quarter
-- Revenue pivot using conditional aggregation
SELECT region,
       SUM(CASE WHEN quarter = 'Q1' THEN revenue ELSE 0 END) AS q1,
       SUM(CASE WHEN quarter = 'Q2' THEN revenue ELSE 0 END) AS q2,
       SUM(CASE WHEN quarter = 'Q3' THEN revenue ELSE 0 END) AS q3,
       SUM(CASE WHEN quarter = 'Q4' THEN revenue ELSE 0 END) AS q4
FROM sales_view GROUP BY region ORDER BY region;

-- name: category_margin
-- Profit margin by category, keeping categories with over 100 orders
SELECT category, COUNT(*) AS orders, SUM(revenue) AS revenue,
       ROUND(100.0 * SUM(profit) / SUM(revenue), 1) AS margin_pct
FROM sales_view GROUP BY category HAVING COUNT(*) > 100 ORDER BY margin_pct DESC;
