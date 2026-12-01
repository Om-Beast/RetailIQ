-- Business question: Do acquired customer cohorts continue purchasing?
-- All monetary outputs are integer paise unless a ratio is named.
WITH a AS (SELECT customer_id,DATE_TRUNC('month',MIN(order_date)) cohort FROM fact_sales WHERE fulfilled_qty>0 GROUP BY customer_id),
 active AS (SELECT DISTINCT customer_id,DATE_TRUNC('month',order_date) AS month FROM fact_sales WHERE fulfilled_qty>0),
 sizes AS (SELECT cohort,COUNT(*) cohort_size FROM a GROUP BY cohort)
 SELECT a.cohort::date,active.month::date,sizes.cohort_size,COUNT(*) active_customers,COUNT(*)::numeric/sizes.cohort_size retention
 FROM a JOIN active USING(customer_id) JOIN sizes USING(cohort) GROUP BY a.cohort,active.month,sizes.cohort_size ORDER BY 1,2;
