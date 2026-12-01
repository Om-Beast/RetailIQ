-- Business question: What is cumulative realised revenue through the period?
-- All monetary outputs are integer paise unless a ratio is named.
WITH d AS (SELECT order_date,SUM(net_revenue_paise) revenue_paise FROM fact_sales GROUP BY order_date)
 SELECT *,SUM(revenue_paise) OVER(ORDER BY order_date ROWS UNBOUNDED PRECEDING) running_revenue_paise FROM d ORDER BY order_date;
