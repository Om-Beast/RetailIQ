-- Business question: Do enriched sales refunds equal the independent return fact?
-- All monetary outputs are integer paise unless a ratio is named.
WITH r AS (SELECT line_id,SUM(refund_paise) refunds,SUM(returned_qty) returned FROM fact_returns GROUP BY line_id)
 SELECT COUNT(*) mismatched_lines FROM fact_sales s LEFT JOIN r USING(line_id)
 WHERE s.refund_paise<>COALESCE(r.refunds,0) OR s.returned_qty<>COALESCE(r.returned,0);
