-- Business question: Which stock positions should enter a replenishment review?
-- All monetary outputs are integer paise unless a ratio is named.
WITH daily AS (SELECT product_id,warehouse_id,order_date,SUM(fulfilled_qty)::numeric units FROM fact_sales WHERE order_date BETWEEN DATE '2026-09-02' AND DATE '2026-11-30' GROUP BY 1,2,3),
 d AS (SELECT product_id,warehouse_id,SUM(units)/90 mean_demand,SQRT(GREATEST(0,SUM(units*units)/90-POWER(SUM(units)/90,2))) daily_std FROM daily GROUP BY 1,2),
 calc AS (SELECT p.sku,i.warehouse_id,i.on_hand_qty,i.on_order_qty,u.lead_time_days,u.moq,COALESCE(d.mean_demand,0) mean_demand,
 CEIL(1.65*COALESCE(d.daily_std,0)*SQRT(u.lead_time_days+7)) safety
 FROM fact_inventory_snapshot i JOIN dim_product p USING(product_id) JOIN dim_supplier u USING(supplier_id) LEFT JOIN d USING(product_id,warehouse_id)
 WHERE i.snapshot_date=DATE '2026-11-30')
 SELECT *,CEIL(GREATEST(0,mean_demand*(lead_time_days+7)+safety-on_hand_qty-on_order_qty)/moq)*moq reorder_qty FROM calc ORDER BY reorder_qty DESC;
