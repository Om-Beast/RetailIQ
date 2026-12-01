-- Business question: Which month, channel and category combinations miss plan?
-- All monetary outputs are integer paise unless a ratio is named.
WITH a AS (SELECT DATE_TRUNC('month',s.order_date)::date month_start,s.channel_id,p.category,s.warehouse_id,SUM(s.net_revenue_paise) actual_paise
 FROM fact_sales s JOIN dim_product p USING(product_id) GROUP BY 1,2,3,4)
 SELECT t.month_start,c.channel,t.category,t.warehouse_id,t.target_revenue_paise,COALESCE(a.actual_paise,0) actual_paise,
 COALESCE(a.actual_paise,0)-t.target_revenue_paise variance_paise,COALESCE(a.actual_paise,0)::numeric/NULLIF(t.target_revenue_paise,0) achievement
 FROM fact_sales_targets t LEFT JOIN a USING(month_start,channel_id,category,warehouse_id) JOIN dim_channel c USING(channel_id) ORDER BY variance_paise;
