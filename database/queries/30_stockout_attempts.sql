-- Business question: Which SKUs lose the largest share of order attempts?
-- All monetary outputs are integer paise unless a ratio is named.
SELECT p.sku,p.category,COUNT(*) FILTER(WHERE s.status='stockout') stockout_lines,COUNT(*) attempted_lines,
 COUNT(*) FILTER(WHERE s.status='stockout')::numeric/COUNT(*) stockout_attempt_rate FROM fact_sales s JOIN dim_product p USING(product_id)
 GROUP BY p.sku,p.category HAVING COUNT(*)>=50 ORDER BY stockout_attempt_rate DESC LIMIT 50;
