-- Business question: Where are the largest gaps between receipts?
-- All monetary outputs are integer paise unless a ratio is named.
WITH r AS (SELECT DISTINCT product_id,warehouse_id,movement_date FROM fact_inventory_movements WHERE movement_type='receipt'),
 gaps AS (SELECT *,LEAD(movement_date) OVER(PARTITION BY product_id,warehouse_id ORDER BY movement_date)-movement_date days_to_next_receipt FROM r)
 SELECT p.sku,g.* FROM gaps g JOIN dim_product p USING(product_id) WHERE days_to_next_receipt IS NOT NULL ORDER BY days_to_next_receipt DESC LIMIT 50;
