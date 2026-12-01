-- Business question: What is each customer's highest-spend category?
-- All monetary outputs are integer paise unless a ratio is named.
WITH a AS (SELECT customer_id,p.category,SUM(net_revenue_paise) revenue_paise FROM fact_sales s JOIN dim_product p USING(product_id) WHERE fulfilled_qty>0 GROUP BY 1,2),
 ranked AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY customer_id ORDER BY revenue_paise DESC,category) rn FROM a)
 SELECT customer_id,category,revenue_paise FROM ranked WHERE rn=1 ORDER BY revenue_paise DESC LIMIT 100;
