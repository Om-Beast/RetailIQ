-- Business question: How does contribution vary with discount depth?
-- All monetary outputs are integer paise unless a ratio is named.
SELECT CASE WHEN discount_rate<.15 THEN '<15%' WHEN discount_rate<.3 THEN '15-29%' WHEN discount_rate<.45 THEN '30-44%' ELSE '45%+' END discount_band,
 SUM(net_revenue_paise) revenue_paise,SUM(contribution_paise)::numeric/NULLIF(SUM(net_revenue_paise),0) contribution_margin,COUNT(*) fulfilled_lines
 FROM fact_sales WHERE fulfilled_qty>0 GROUP BY 1 ORDER BY MIN(discount_rate);
