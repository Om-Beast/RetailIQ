-- Business question: Which customer regions contribute the most?
-- All monetary outputs are integer paise unless a ratio is named.
SELECT c.region,SUM(s.net_revenue_paise) revenue_paise,SUM(s.contribution_paise) contribution_paise,
 COUNT(DISTINCT CASE WHEN s.fulfilled_qty>0 THEN s.order_id END) orders FROM fact_sales s JOIN dim_customer c USING(customer_id) GROUP BY c.region ORDER BY revenue_paise DESC;
