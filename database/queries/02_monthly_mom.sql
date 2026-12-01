-- Business question: Which months grew or declined?
-- All monetary outputs are integer paise unless a ratio is named.
WITH m AS (SELECT DATE_TRUNC('month',order_date)::date AS month,SUM(net_revenue_paise) AS revenue_paise
 FROM fact_sales GROUP BY 1) SELECT *,LAG(revenue_paise) OVER(ORDER BY month) AS previous_paise,
 revenue_paise::numeric/NULLIF(LAG(revenue_paise) OVER(ORDER BY month),0)-1 AS mom FROM m ORDER BY month;
