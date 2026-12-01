-- Business question: Which categories contribute the most revenue?
-- All monetary outputs are integer paise unless a ratio is named.
WITH c AS (SELECT p.category,SUM(s.net_revenue_paise) revenue_paise,SUM(s.gross_profit_paise) profit_paise
 FROM fact_sales s JOIN dim_product p USING(product_id) GROUP BY p.category)
 SELECT *,RANK() OVER(ORDER BY revenue_paise DESC) revenue_rank FROM c ORDER BY revenue_rank;
