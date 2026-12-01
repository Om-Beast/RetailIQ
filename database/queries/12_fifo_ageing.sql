-- Business question: How old are the units still held at the cutoff?
-- All monetary outputs are integer paise unless a ratio is named.
SELECT CASE WHEN DATE '2026-11-30'-original_receipt_date<=30 THEN '0-30' WHEN DATE '2026-11-30'-original_receipt_date<=60 THEN '31-60'
 WHEN DATE '2026-11-30'-original_receipt_date<=90 THEN '61-90' WHEN DATE '2026-11-30'-original_receipt_date<=180 THEN '91-180' ELSE '180+' END age_bucket,
 SUM(remaining_qty) units,SUM(remaining_qty*unit_cost_paise) value_paise FROM inventory_receipt_layers GROUP BY 1 ORDER BY MIN(DATE '2026-11-30'-original_receipt_date);
