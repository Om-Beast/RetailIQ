-- Business question: What share of purchasing customers bought more than once?
-- All monetary outputs are integer paise unless a ratio is named.
SELECT COUNT(*) customers,COUNT(*) FILTER(WHERE orders>1) repeat_customers,
 COUNT(*) FILTER(WHERE orders>1)::numeric/NULLIF(COUNT(*),0) repeat_rate
 FROM (SELECT customer_id,COUNT(DISTINCT order_id) orders FROM fact_sales WHERE fulfilled_qty>0 GROUP BY customer_id) c;
