-- Business question: Which SKUs produce the highest gross profit?
-- All monetary outputs are integer paise unless a ratio is named.
SELECT p.sku,p.category,SUM(s.gross_profit_paise) profit_paise,
 DENSE_RANK() OVER(PARTITION BY p.category ORDER BY SUM(s.gross_profit_paise) DESC) category_rank
 FROM fact_sales s JOIN dim_product p USING(product_id) GROUP BY p.sku,p.category ORDER BY profit_paise DESC LIMIT 50;
