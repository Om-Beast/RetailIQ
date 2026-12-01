-- Business question: Do stock movements reconcile for every SKU and warehouse?
-- All monetary outputs are integer paise unless a ratio is named.
WITH m AS (SELECT product_id,warehouse_id,SUM(quantity) closing_qty FROM fact_inventory_movements GROUP BY 1,2)
 SELECT i.product_id,i.warehouse_id,i.on_hand_qty,COALESCE(m.closing_qty,0) movement_balance,i.on_hand_qty-COALESCE(m.closing_qty,0) variance
 FROM fact_inventory_snapshot i LEFT JOIN m USING(product_id,warehouse_id) WHERE i.snapshot_date=DATE '2026-11-30' ORDER BY ABS(i.on_hand_qty-COALESCE(m.closing_qty,0)) DESC;
