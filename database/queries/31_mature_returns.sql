-- Business question: How do return rates change when recent, immature orders are excluded?
-- All monetary outputs are integer paise unless a ratio is named.
SELECT c.channel,SUM(s.returned_qty)::numeric/NULLIF(SUM(s.fulfilled_qty),0) mature_unit_return_rate,
 SUM(s.fulfilled_qty) shipped_units FROM fact_sales s JOIN dim_channel c USING(channel_id) WHERE s.order_date<=DATE '2026-11-05' GROUP BY c.channel ORDER BY mature_unit_return_rate DESC;
