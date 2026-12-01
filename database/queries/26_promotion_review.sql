-- Business question: Which promotion rules coincide with weak contribution?
-- All monetary outputs are integer paise unless a ratio is named.
SELECT p.promotion,SUM(s.discount_paise) discounts_paise,SUM(s.net_revenue_paise) revenue_paise,
 SUM(s.contribution_paise)::numeric/NULLIF(SUM(s.net_revenue_paise),0) contribution_margin FROM fact_sales s JOIN dim_promotion p USING(promotion_id) GROUP BY p.promotion ORDER BY contribution_margin;
