-- Business question: Which SKUs account for the first 80% of revenue?
-- All monetary outputs are integer paise unless a ratio is named.
WITH p AS (SELECT product_id,SUM(net_revenue_paise) revenue_paise FROM fact_sales GROUP BY product_id),
 c AS (SELECT *,COALESCE(SUM(revenue_paise) OVER(ORDER BY revenue_paise DESC,product_id ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING),0)::numeric/NULLIF(SUM(revenue_paise) OVER(),0) share_before FROM p)
 SELECT p.sku,c.*,CASE WHEN share_before<.8 THEN 'A' WHEN share_before<.95 THEN 'B' ELSE 'C' END abc FROM c JOIN dim_product p USING(product_id) ORDER BY revenue_paise DESC;
