-- Business question: How does monthly revenue compare with the same month last year?
-- All monetary outputs are integer paise unless a ratio is named.
WITH m AS (SELECT DATE_TRUNC('month',order_date)::date AS month,SUM(net_revenue_paise) revenue_paise FROM fact_sales GROUP BY 1)
 SELECT *,revenue_paise::numeric/NULLIF(LAG(revenue_paise,12) OVER(ORDER BY month),0)-1 AS yoy FROM m ORDER BY month;
