-- Business question: Is channel mix associated with changes in contribution?
-- All monetary outputs are integer paise unless a ratio is named.
WITH m AS (SELECT DATE_TRUNC('month',s.order_date)::date AS month,c.channel,SUM(net_revenue_paise) revenue_paise,SUM(contribution_paise) contribution_paise
 FROM fact_sales s JOIN dim_channel c USING(channel_id) GROUP BY 1,2)
 SELECT *,revenue_paise::numeric/NULLIF(SUM(revenue_paise) OVER(PARTITION BY month),0) revenue_share,
 contribution_paise::numeric/NULLIF(revenue_paise,0) contribution_margin FROM m ORDER BY month,channel;
