-- Business question: Where is the current inventory capital held?
-- All monetary outputs are integer paise unless a ratio is named.
SELECT w.warehouse,SUM(i.on_hand_qty) units,SUM(i.inventory_value_paise) value_paise
 FROM fact_inventory_snapshot i JOIN dim_warehouse w USING(warehouse_id)
 WHERE i.snapshot_date=(SELECT MAX(snapshot_date) FROM fact_inventory_snapshot) GROUP BY w.warehouse ORDER BY value_paise DESC;
