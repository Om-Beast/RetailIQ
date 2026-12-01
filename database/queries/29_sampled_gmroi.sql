-- Business question: Which categories earn the most gross profit per inventory rupee?
-- All monetary outputs are integer paise unless a ratio is named.
WITH daily_value AS (SELECT i.snapshot_date,p.category,SUM(i.inventory_value_paise) value_paise FROM fact_inventory_snapshot i JOIN dim_product p USING(product_id) GROUP BY 1,2),
 avg_value AS (SELECT category,AVG(value_paise) average_sampled_inventory_paise FROM daily_value GROUP BY category),
 gp AS (SELECT p.category,SUM(s.gross_profit_paise) profit_paise,SUM(s.cogs_paise) cogs_paise FROM fact_sales s JOIN dim_product p USING(product_id) GROUP BY p.category)
 SELECT *,profit_paise/NULLIF(average_sampled_inventory_paise,0) period_gmroi,cogs_paise/NULLIF(average_sampled_inventory_paise,0) period_turnover FROM gp JOIN avg_value USING(category) ORDER BY period_gmroi DESC;
