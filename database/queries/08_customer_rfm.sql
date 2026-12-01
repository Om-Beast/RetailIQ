-- Business question: Which customers have the strongest recent purchase history?
-- All monetary outputs are integer paise unless a ratio is named.
WITH r AS (SELECT customer_id,DATE '2026-11-30'-MAX(order_date) recency_days,COUNT(DISTINCT order_id) frequency,SUM(net_revenue_paise) monetary_paise
 FROM fact_sales WHERE fulfilled_qty>0 GROUP BY customer_id)
 SELECT *,6-NTILE(5) OVER(ORDER BY recency_days,customer_id) r_score,NTILE(5) OVER(ORDER BY frequency,customer_id) f_score,
 NTILE(5) OVER(ORDER BY monetary_paise,customer_id) m_score FROM r ORDER BY monetary_paise DESC;
