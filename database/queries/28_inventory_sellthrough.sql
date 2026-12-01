-- Business question: How much available stock was shipped during the full simulation?
-- All monetary outputs are integer paise unless a ratio is named.
WITH m AS (SELECT product_id,SUM(quantity) FILTER(WHERE quantity>0) available_units,-SUM(quantity) FILTER(WHERE movement_type='sale') shipped_units FROM fact_inventory_movements GROUP BY product_id)
 SELECT p.category,SUM(m.shipped_units) shipped_units,SUM(m.available_units) available_units,SUM(m.shipped_units)::numeric/NULLIF(SUM(m.available_units),0) gross_sellthrough
 FROM m JOIN dim_product p USING(product_id) GROUP BY p.category ORDER BY gross_sellthrough DESC;
