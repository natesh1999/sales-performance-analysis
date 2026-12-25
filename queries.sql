-- Revenue and profit by region
SELECT region, SUM(revenue) AS revenue, SUM(profit) AS profit
FROM sales GROUP BY region ORDER BY revenue DESC;

-- Month-on-month revenue growth (CTE and LAG window function)
WITH monthly AS (
    SELECT month, SUM(revenue) AS revenue FROM sales GROUP BY month
)
SELECT month, revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
             / LAG(revenue) OVER (ORDER BY month), 1) AS growth_pct
FROM monthly ORDER BY month;

-- Product ranking by profit
SELECT product, SUM(profit) AS profit,
       RANK() OVER (ORDER BY SUM(profit) DESC) AS profit_rank
FROM sales GROUP BY product ORDER BY profit_rank;
