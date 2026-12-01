-- Aggregate independent facts before joining. Do not join sales to raw return events.
CREATE OR REPLACE VIEW vw_daily_sales AS
SELECT order_date,channel_id,warehouse_id,SUM(net_revenue_paise) net_revenue_paise,
SUM(gross_profit_paise) gross_profit_paise,SUM(contribution_paise) contribution_paise
FROM fact_sales GROUP BY order_date,channel_id,warehouse_id;
CREATE OR REPLACE VIEW vw_latest_inventory AS
SELECT * FROM fact_inventory_snapshot WHERE snapshot_date=(SELECT MAX(snapshot_date) FROM fact_inventory_snapshot);
