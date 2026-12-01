-- Business question: Which return reasons account for the most units and refunds?
-- All monetary outputs are integer paise unless a ratio is named.
SELECT reason,SUM(returned_qty) returned_units,SUM(refund_paise) refund_paise FROM fact_returns GROUP BY reason ORDER BY returned_units DESC;
