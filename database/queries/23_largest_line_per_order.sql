-- Business question: Which line contributes the most revenue to each order?
-- All monetary outputs are integer paise unless a ratio is named.
WITH r AS (SELECT order_id,line_id,product_id,net_revenue_paise,ROW_NUMBER() OVER(PARTITION BY order_id ORDER BY net_revenue_paise DESC,line_id) position
 FROM fact_sales WHERE fulfilled_qty>0) SELECT * FROM r WHERE position=1 ORDER BY net_revenue_paise DESC LIMIT 50;
