-- Business question: How much gross sales becomes contribution?
-- All monetary outputs are integer paise unless a ratio is named.
SELECT SUM(gross_sales_paise) AS gross_paise, SUM(discount_paise) AS discount_paise,
 SUM(refund_paise) AS refunds_paise, SUM(net_revenue_paise) AS revenue_paise,
 SUM(cogs_paise) AS cogs_paise, SUM(gross_profit_paise) AS gross_profit_paise,
 SUM(contribution_paise) AS contribution_paise,
 COUNT(DISTINCT CASE WHEN fulfilled_qty>0 THEN order_id END) AS orders FROM fact_sales;
