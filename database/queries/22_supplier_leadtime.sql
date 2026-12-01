-- Business question: Which suppliers frequently miss expected dates?
-- All monetary outputs are integer paise unless a ratio is named.
SELECT u.supplier,COUNT(*) received_pos,AVG(p.receipt_date-p.ordered_date) actual_lead_days,
 AVG(p.receipt_date-p.expected_date) average_delay_days,COUNT(*) FILTER(WHERE p.receipt_date>p.expected_date)::numeric/COUNT(*) late_share
 FROM fact_purchase_orders p JOIN dim_supplier u USING(supplier_id) WHERE p.status='received' GROUP BY u.supplier ORDER BY average_delay_days DESC;
