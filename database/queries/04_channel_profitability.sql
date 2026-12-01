-- Business question: Does the highest-revenue channel also have the highest margin?
-- All monetary outputs are integer paise unless a ratio is named.
SELECT c.channel,SUM(s.net_revenue_paise) revenue_paise,SUM(s.contribution_paise) contribution_paise,
 SUM(s.contribution_paise)::numeric/NULLIF(SUM(s.net_revenue_paise),0) contribution_margin,
 SUM(s.returned_qty)::numeric/NULLIF(SUM(s.fulfilled_qty),0) unit_return_rate
 FROM fact_sales s INNER JOIN dim_channel c USING(channel_id) GROUP BY c.channel ORDER BY revenue_paise DESC;
