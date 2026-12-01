-- Business question: Where could stock transfers reduce an imbalance?
-- All monetary outputs are integer paise unless a ratio is named.
WITH d AS (SELECT product_id,warehouse_id,SUM(fulfilled_qty)::numeric/90 daily FROM fact_sales WHERE order_date BETWEEN DATE '2026-09-02' AND DATE '2026-11-30' GROUP BY 1,2),
 cover AS (SELECT i.product_id,i.warehouse_id,i.on_hand_qty,COALESCE(d.daily,0) daily,i.on_hand_qty/NULLIF(d.daily,0) cover_days FROM fact_inventory_snapshot i LEFT JOIN d USING(product_id,warehouse_id) WHERE i.snapshot_date=DATE '2026-11-30')
 SELECT p.sku,source.warehouse_id source_warehouse,dest.warehouse_id destination_warehouse,source.on_hand_qty source_stock,dest.cover_days destination_cover,
 LEAST(source.on_hand_qty,CEIL(dest.daily*14)) suggested_units FROM cover source JOIN cover dest ON source.product_id=dest.product_id AND source.warehouse_id<>dest.warehouse_id
 JOIN dim_product p ON p.product_id=source.product_id WHERE (source.cover_days>90 OR source.daily=0) AND source.on_hand_qty>12 AND dest.cover_days<14 ORDER BY dest.cover_days LIMIT 50;
