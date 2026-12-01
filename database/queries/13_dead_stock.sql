-- Business question: Which old stock has no recent fulfilled demand?
-- All monetary outputs are integer paise unless a ratio is named.
WITH demand AS (SELECT product_id,warehouse_id,SUM(fulfilled_qty) units FROM fact_sales WHERE order_date BETWEEN DATE '2026-09-02' AND DATE '2026-11-30' GROUP BY 1,2)
 SELECT p.sku,l.warehouse_id,SUM(l.remaining_qty) dead_units,SUM(l.remaining_qty*l.unit_cost_paise) cost_exposed_paise
 FROM inventory_receipt_layers l JOIN dim_product p USING(product_id) LEFT JOIN demand d USING(product_id,warehouse_id)
 WHERE DATE '2026-11-30'-l.original_receipt_date>180 AND COALESCE(d.units,0)=0 GROUP BY p.sku,l.warehouse_id ORDER BY cost_exposed_paise DESC;
