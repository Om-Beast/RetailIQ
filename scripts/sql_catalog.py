"""Business questions and executable PostgreSQL analyses, with repeatable outputs."""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]
QUERIES=[
('executive_reconciliation','How much gross sales becomes contribution?',"""SELECT SUM(gross_sales_paise) AS gross_paise, SUM(discount_paise) AS discount_paise,
 SUM(refund_paise) AS refunds_paise, SUM(net_revenue_paise) AS revenue_paise,
 SUM(cogs_paise) AS cogs_paise, SUM(gross_profit_paise) AS gross_profit_paise,
 SUM(contribution_paise) AS contribution_paise,
 COUNT(DISTINCT CASE WHEN fulfilled_qty>0 THEN order_id END) AS orders FROM fact_sales;""",
'Read the bridge in paise. Orders are distinct fulfilled orders; an attempted order is not revenue.','Review the largest cost deductions before expanding discounts.'),
('monthly_mom','Which months grew or declined?',"""WITH m AS (SELECT DATE_TRUNC('month',order_date)::date AS month,SUM(net_revenue_paise) AS revenue_paise
 FROM fact_sales GROUP BY 1) SELECT *,LAG(revenue_paise) OVER(ORDER BY month) AS previous_paise,
 revenue_paise::numeric/NULLIF(LAG(revenue_paise) OVER(ORDER BY month),0)-1 AS mom FROM m ORDER BY month;""",
'The first month has no previous observation. Growth is a ratio of aggregate currency amounts.','Investigate channel mix and promotion intensity in declining months.'),
('monthly_yoy','How does monthly revenue compare with the same month last year?',"""WITH m AS (SELECT DATE_TRUNC('month',order_date)::date AS month,SUM(net_revenue_paise) revenue_paise FROM fact_sales GROUP BY 1)
 SELECT *,revenue_paise::numeric/NULLIF(LAG(revenue_paise,12) OVER(ORDER BY month),0)-1 AS yoy FROM m ORDER BY month;""",
'The simulation includes every month. The first 12 observations have no prior-year baseline.','Use annual seasonality before attributing a change to a campaign.'),
('channel_profitability','Does the highest-revenue channel also have the highest margin?',"""SELECT c.channel,SUM(s.net_revenue_paise) revenue_paise,SUM(s.contribution_paise) contribution_paise,
 SUM(s.contribution_paise)::numeric/NULLIF(SUM(s.net_revenue_paise),0) contribution_margin,
 SUM(s.returned_qty)::numeric/NULLIF(SUM(s.fulfilled_qty),0) unit_return_rate
 FROM fact_sales s INNER JOIN dim_channel c USING(channel_id) GROUP BY c.channel ORDER BY revenue_paise DESC;""",
'Contribution includes fees, shipping and return processing. Fixed overhead is excluded.','Use contribution and service quality when allocating incremental channel spend.'),
('category_ranking','Which categories contribute the most revenue?',"""WITH c AS (SELECT p.category,SUM(s.net_revenue_paise) revenue_paise,SUM(s.gross_profit_paise) profit_paise
 FROM fact_sales s JOIN dim_product p USING(product_id) GROUP BY p.category)
 SELECT *,RANK() OVER(ORDER BY revenue_paise DESC) revenue_rank FROM c ORDER BY revenue_rank;""",
'Ranking is based on the same returned-order revenue definition used in the dashboard.','Prioritise commercially significant categories for range reviews.'),
('sku_margin_rank','Which SKUs produce the highest gross profit?',"""SELECT p.sku,p.category,SUM(s.gross_profit_paise) profit_paise,
 DENSE_RANK() OVER(PARTITION BY p.category ORDER BY SUM(s.gross_profit_paise) DESC) category_rank
 FROM fact_sales s JOIN dim_product p USING(product_id) GROUP BY p.sku,p.category ORDER BY profit_paise DESC LIMIT 50;""",
'Dense rank preserves ties within each category. These are SKU, not style, results.','Check availability on the strongest profit-generating sizes and colours.'),
('abc_pareto','Which SKUs account for the first 80% of revenue?',"""WITH p AS (SELECT product_id,SUM(net_revenue_paise) revenue_paise FROM fact_sales GROUP BY product_id),
 c AS (SELECT *,COALESCE(SUM(revenue_paise) OVER(ORDER BY revenue_paise DESC,product_id ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING),0)::numeric/NULLIF(SUM(revenue_paise) OVER(),0) share_before FROM p)
 SELECT p.sku,c.*,CASE WHEN share_before<.8 THEN 'A' WHEN share_before<.95 THEN 'B' ELSE 'C' END abc FROM c JOIN dim_product p USING(product_id) ORDER BY revenue_paise DESC;""",
'The SKU crossing a threshold stays in the preceding class. Ties use product ID for deterministic results.','Protect availability of A items while reviewing the economics of C inventory.'),
('customer_rfm','Which customers have the strongest recent purchase history?',"""WITH r AS (SELECT customer_id,DATE '2026-11-30'-MAX(order_date) recency_days,COUNT(DISTINCT order_id) frequency,SUM(net_revenue_paise) monetary_paise
 FROM fact_sales WHERE fulfilled_qty>0 GROUP BY customer_id)
 SELECT *,6-NTILE(5) OVER(ORDER BY recency_days,customer_id) r_score,NTILE(5) OVER(ORDER BY frequency,customer_id) f_score,
 NTILE(5) OVER(ORDER BY monetary_paise,customer_id) m_score FROM r ORDER BY monetary_paise DESC;""",
'SQL NTILE uses customer-ID tie breaks; Python uses average-rank quintiles. Exact tied scores can differ, and neither score is predictive CLV.','Use segment-specific retention messages, not indiscriminate discounts.'),
('repeat_purchase','What share of purchasing customers bought more than once?',"""SELECT COUNT(*) customers,COUNT(*) FILTER(WHERE orders>1) repeat_customers,
 COUNT(*) FILTER(WHERE orders>1)::numeric/NULLIF(COUNT(*),0) repeat_rate
 FROM (SELECT customer_id,COUNT(DISTINCT order_id) orders FROM fact_sales WHERE fulfilled_qty>0 GROUP BY customer_id) c;""",
'A multi-line order is counted once. The denominator contains actual buyers.','Track the second-purchase experience for new customers.'),
('cohort_retention','Do acquired customer cohorts continue purchasing?',"""WITH a AS (SELECT customer_id,DATE_TRUNC('month',MIN(order_date)) cohort FROM fact_sales WHERE fulfilled_qty>0 GROUP BY customer_id),
 active AS (SELECT DISTINCT customer_id,DATE_TRUNC('month',order_date) AS month FROM fact_sales WHERE fulfilled_qty>0),
 sizes AS (SELECT cohort,COUNT(*) cohort_size FROM a GROUP BY cohort)
 SELECT a.cohort::date,active.month::date,sizes.cohort_size,COUNT(*) active_customers,COUNT(*)::numeric/sizes.cohort_size retention
 FROM a JOIN active USING(customer_id) JOIN sizes USING(cohort) GROUP BY a.cohort,active.month,sizes.cohort_size ORDER BY 1,2;""",
'Only observed periods appear. Future months are unavailable, not zero retention.','Compare cohorts at equal maturity before judging retention.'),
('latest_inventory','Where is the current inventory capital held?',"""SELECT w.warehouse,SUM(i.on_hand_qty) units,SUM(i.inventory_value_paise) value_paise
 FROM fact_inventory_snapshot i JOIN dim_warehouse w USING(warehouse_id)
 WHERE i.snapshot_date=(SELECT MAX(snapshot_date) FROM fact_inventory_snapshot) GROUP BY w.warehouse ORDER BY value_paise DESC;""",
'Inventory is a point-in-time balance. Never sum month-end balances into a stock quantity.','Review capital allocation between warehouses before placing new orders.'),
('fifo_ageing','How old are the units still held at the cutoff?',"""SELECT CASE WHEN DATE '2026-11-30'-original_receipt_date<=30 THEN '0-30' WHEN DATE '2026-11-30'-original_receipt_date<=60 THEN '31-60'
 WHEN DATE '2026-11-30'-original_receipt_date<=90 THEN '61-90' WHEN DATE '2026-11-30'-original_receipt_date<=180 THEN '91-180' ELSE '180+' END age_bucket,
 SUM(remaining_qty) units,SUM(remaining_qty*unit_cost_paise) value_paise FROM inventory_receipt_layers GROUP BY 1 ORDER BY MIN(DATE '2026-11-30'-original_receipt_date);""",
'Age comes from remaining receipt layers. Resalable returns preserve original receipt dates.','Review older layers for transfers and controlled clearance.'),
('dead_stock','Which old stock has no recent fulfilled demand?',"""WITH demand AS (SELECT product_id,warehouse_id,SUM(fulfilled_qty) units FROM fact_sales WHERE order_date BETWEEN DATE '2026-09-02' AND DATE '2026-11-30' GROUP BY 1,2)
 SELECT p.sku,l.warehouse_id,SUM(l.remaining_qty) dead_units,SUM(l.remaining_qty*l.unit_cost_paise) cost_exposed_paise
 FROM inventory_receipt_layers l JOIN dim_product p USING(product_id) LEFT JOIN demand d USING(product_id,warehouse_id)
 WHERE DATE '2026-11-30'-l.original_receipt_date>180 AND COALESCE(d.units,0)=0 GROUP BY p.sku,l.warehouse_id ORDER BY cost_exposed_paise DESC;""",
'The LEFT JOIN retains SKUs with no demand records. Cost exposure is not a promised cash recovery.','Pause procurement and review clearances for these positions.'),
('reorder_plan','Which stock positions should enter a replenishment review?',"""WITH daily AS (SELECT product_id,warehouse_id,order_date,SUM(fulfilled_qty)::numeric units FROM fact_sales WHERE order_date BETWEEN DATE '2026-09-02' AND DATE '2026-11-30' GROUP BY 1,2,3),
 d AS (SELECT product_id,warehouse_id,SUM(units)/90 mean_demand,SQRT(GREATEST(0,SUM(units*units)/90-POWER(SUM(units)/90,2))) daily_std FROM daily GROUP BY 1,2),
 calc AS (SELECT p.sku,i.warehouse_id,i.on_hand_qty,i.on_order_qty,u.lead_time_days,u.moq,COALESCE(d.mean_demand,0) mean_demand,
 CEIL(1.65*COALESCE(d.daily_std,0)*SQRT(u.lead_time_days+7)) safety
 FROM fact_inventory_snapshot i JOIN dim_product p USING(product_id) JOIN dim_supplier u USING(supplier_id) LEFT JOIN d USING(product_id,warehouse_id)
 WHERE i.snapshot_date=DATE '2026-11-30')
 SELECT *,CEIL(GREATEST(0,mean_demand*(lead_time_days+7)+safety-on_hand_qty-on_order_qty)/moq)*moq reorder_qty FROM calc ORDER BY reorder_qty DESC;""",
'All 90 calendar days enter the denominator. Supply position includes outstanding purchase orders.','Review inbound receipt dates and lost sales before approving orders.'),
('inventory_reconciliation','Do stock movements reconcile for every SKU and warehouse?',"""WITH m AS (SELECT product_id,warehouse_id,SUM(quantity) closing_qty FROM fact_inventory_movements GROUP BY 1,2)
 SELECT i.product_id,i.warehouse_id,i.on_hand_qty,COALESCE(m.closing_qty,0) movement_balance,i.on_hand_qty-COALESCE(m.closing_qty,0) variance
 FROM fact_inventory_snapshot i LEFT JOIN m USING(product_id,warehouse_id) WHERE i.snapshot_date=DATE '2026-11-30' ORDER BY ABS(i.on_hand_qty-COALESCE(m.closing_qty,0)) DESC;""",
'Every variance should be exactly zero units. Opening stock is an explicit movement.','Block publication if any position fails reconciliation.'),
('return_reasons','Which return reasons account for the most units and refunds?',"""SELECT reason,SUM(returned_qty) returned_units,SUM(refund_paise) refund_paise FROM fact_returns GROUP BY reason ORDER BY returned_units DESC;""",
'Reasons are categorical simulation outcomes. Refunds reflect actual partial-return quantities.','Inspect fit-related reasons alongside size-level demand and returns.'),
('return_fact_reconciliation','Do enriched sales refunds equal the independent return fact?',"""WITH r AS (SELECT line_id,SUM(refund_paise) refunds,SUM(returned_qty) returned FROM fact_returns GROUP BY line_id)
 SELECT COUNT(*) mismatched_lines FROM fact_sales s LEFT JOIN r USING(line_id)
 WHERE s.refund_paise<>COALESCE(r.refunds,0) OR s.returned_qty<>COALESCE(r.returned,0);""",
'Return facts are aggregated to their sales-line grain before joining. Expected mismatches are zero.','Fail the reporting run on a return reconciliation mismatch.'),
('discount_profitability','How does contribution vary with discount depth?',"""SELECT CASE WHEN discount_rate<.15 THEN '<15%' WHEN discount_rate<.3 THEN '15-29%' WHEN discount_rate<.45 THEN '30-44%' ELSE '45%+' END discount_band,
 SUM(net_revenue_paise) revenue_paise,SUM(contribution_paise)::numeric/NULLIF(SUM(net_revenue_paise),0) contribution_margin,COUNT(*) fulfilled_lines
 FROM fact_sales WHERE fulfilled_qty>0 GROUP BY 1 ORDER BY MIN(discount_rate);""",
'Band comparisons mix products and channels. They do not prove a causal discount effect.','Review deeply discounted, low-contribution ranges before the next campaign.'),
('regional_sales','Which customer regions contribute the most?',"""SELECT c.region,SUM(s.net_revenue_paise) revenue_paise,SUM(s.contribution_paise) contribution_paise,
 COUNT(DISTINCT CASE WHEN s.fulfilled_qty>0 THEN s.order_id END) orders FROM fact_sales s JOIN dim_customer c USING(customer_id) GROUP BY c.region ORDER BY revenue_paise DESC;""",
'Region belongs to the customer; warehouse is a different operational dimension.','Compare local availability and category preferences before planning supply.'),
('running_revenue','What is cumulative realised revenue through the period?',"""WITH d AS (SELECT order_date,SUM(net_revenue_paise) revenue_paise FROM fact_sales GROUP BY order_date)
 SELECT *,SUM(revenue_paise) OVER(ORDER BY order_date ROWS UNBOUNDED PRECEDING) running_revenue_paise FROM d ORDER BY order_date;""",
'Daily totals are aggregated before the running window is applied.','Compare pace against the seasonally appropriate sales plan.'),
('receipt_gaps','Where are the largest gaps between receipts?',"""WITH r AS (SELECT DISTINCT product_id,warehouse_id,movement_date FROM fact_inventory_movements WHERE movement_type='receipt'),
 gaps AS (SELECT *,LEAD(movement_date) OVER(PARTITION BY product_id,warehouse_id ORDER BY movement_date)-movement_date days_to_next_receipt FROM r)
 SELECT p.sku,g.* FROM gaps g JOIN dim_product p USING(product_id) WHERE days_to_next_receipt IS NOT NULL ORDER BY days_to_next_receipt DESC LIMIT 50;""",
'LEAD measures the next observed receipt, not an assumed supplier commitment.','Investigate receipt gaps on SKUs that also have stockout attempts.'),
('supplier_leadtime','Which suppliers frequently miss expected dates?',"""SELECT u.supplier,COUNT(*) received_pos,AVG(p.receipt_date-p.ordered_date) actual_lead_days,
 AVG(p.receipt_date-p.expected_date) average_delay_days,COUNT(*) FILTER(WHERE p.receipt_date>p.expected_date)::numeric/COUNT(*) late_share
 FROM fact_purchase_orders p JOIN dim_supplier u USING(supplier_id) WHERE p.status='received' GROUP BY u.supplier ORDER BY average_delay_days DESC;""",
'Outstanding POs are excluded from realised lead-time averages.','Update supplier conversations and lead-time assumptions using observed delays.'),
('largest_line_per_order','Which line contributes the most revenue to each order?',"""WITH r AS (SELECT order_id,line_id,product_id,net_revenue_paise,ROW_NUMBER() OVER(PARTITION BY order_id ORDER BY net_revenue_paise DESC,line_id) position
 FROM fact_sales WHERE fulfilled_qty>0) SELECT * FROM r WHERE position=1 ORDER BY net_revenue_paise DESC LIMIT 50;""",
'ROW_NUMBER returns exactly one deterministic line per order.','Use the dominant basket item to inspect purchase and return behaviour.'),
('target_variance','Which month, channel and category combinations miss plan?',"""WITH a AS (SELECT DATE_TRUNC('month',s.order_date)::date month_start,s.channel_id,p.category,s.warehouse_id,SUM(s.net_revenue_paise) actual_paise
 FROM fact_sales s JOIN dim_product p USING(product_id) GROUP BY 1,2,3,4)
 SELECT t.month_start,c.channel,t.category,t.warehouse_id,t.target_revenue_paise,COALESCE(a.actual_paise,0) actual_paise,
 COALESCE(a.actual_paise,0)-t.target_revenue_paise variance_paise,COALESCE(a.actual_paise,0)::numeric/NULLIF(t.target_revenue_paise,0) achievement
 FROM fact_sales_targets t LEFT JOIN a USING(month_start,channel_id,category,warehouse_id) JOIN dim_channel c USING(channel_id) ORDER BY variance_paise;""",
'Facts are aggregated independently to the target grain before joining, avoiding multiplied targets.','Prioritise material negative variances and inspect availability versus demand.'),
('transfer_candidates','Where could stock transfers reduce an imbalance?',"""WITH d AS (SELECT product_id,warehouse_id,SUM(fulfilled_qty)::numeric/90 daily FROM fact_sales WHERE order_date BETWEEN DATE '2026-09-02' AND DATE '2026-11-30' GROUP BY 1,2),
 cover AS (SELECT i.product_id,i.warehouse_id,i.on_hand_qty,COALESCE(d.daily,0) daily,i.on_hand_qty/NULLIF(d.daily,0) cover_days FROM fact_inventory_snapshot i LEFT JOIN d USING(product_id,warehouse_id) WHERE i.snapshot_date=DATE '2026-11-30')
 SELECT p.sku,source.warehouse_id source_warehouse,dest.warehouse_id destination_warehouse,source.on_hand_qty source_stock,dest.cover_days destination_cover,
 LEAST(source.on_hand_qty,CEIL(dest.daily*14)) suggested_units FROM cover source JOIN cover dest ON source.product_id=dest.product_id AND source.warehouse_id<>dest.warehouse_id
 JOIN dim_product p ON p.product_id=source.product_id WHERE (source.cover_days>90 OR source.daily=0) AND source.on_hand_qty>12 AND dest.cover_days<14 ORDER BY dest.cover_days LIMIT 50;""",
'Transfers are advisory candidates. The query does not model transport cost, service time or reserved commitments.','Validate transit time and inbound POs before authorising any transfer.'),
('promotion_review','Which promotion rules coincide with weak contribution?',"""SELECT p.promotion,SUM(s.discount_paise) discounts_paise,SUM(s.net_revenue_paise) revenue_paise,
 SUM(s.contribution_paise)::numeric/NULLIF(SUM(s.net_revenue_paise),0) contribution_margin FROM fact_sales s JOIN dim_promotion p USING(promotion_id) GROUP BY p.promotion ORDER BY contribution_margin;""",
'Campaign exposure is observational. Discounts and channel mix move together by design.','Consider a controlled test before making a broad causal claim.'),
('customer_affinity','What is each customer\'s highest-spend category?',"""WITH a AS (SELECT customer_id,p.category,SUM(net_revenue_paise) revenue_paise FROM fact_sales s JOIN dim_product p USING(product_id) WHERE fulfilled_qty>0 GROUP BY 1,2),
 ranked AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY customer_id ORDER BY revenue_paise DESC,category) rn FROM a)
 SELECT customer_id,category,revenue_paise FROM ranked WHERE rn=1 ORDER BY revenue_paise DESC LIMIT 100;""",
'Affinity is historical spending preference, not a prediction.','Use relevant category content while avoiding unsupported personalisation claims.'),
('inventory_sellthrough','How much available stock was shipped during the full simulation?',"""WITH m AS (SELECT product_id,SUM(quantity) FILTER(WHERE quantity>0) available_units,-SUM(quantity) FILTER(WHERE movement_type='sale') shipped_units FROM fact_inventory_movements GROUP BY product_id)
 SELECT p.category,SUM(m.shipped_units) shipped_units,SUM(m.available_units) available_units,SUM(m.shipped_units)::numeric/NULLIF(SUM(m.available_units),0) gross_sellthrough
 FROM m JOIN dim_product p USING(product_id) GROUP BY p.category ORDER BY gross_sellthrough DESC;""",
'Gross unit sell-through = shipments / (opening + receipts + resalable returns). Returned units can re-enter supply; net sell-through would use retained units.','Compare like categories and time windows when reviewing stock productivity.'),
('sampled_gmroi','Which categories earn the most gross profit per inventory rupee?',"""WITH daily_value AS (SELECT i.snapshot_date,p.category,SUM(i.inventory_value_paise) value_paise FROM fact_inventory_snapshot i JOIN dim_product p USING(product_id) GROUP BY 1,2),
 avg_value AS (SELECT category,AVG(value_paise) average_sampled_inventory_paise FROM daily_value GROUP BY category),
 gp AS (SELECT p.category,SUM(s.gross_profit_paise) profit_paise,SUM(s.cogs_paise) cogs_paise FROM fact_sales s JOIN dim_product p USING(product_id) GROUP BY p.category)
 SELECT *,profit_paise/NULLIF(average_sampled_inventory_paise,0) period_gmroi,cogs_paise/NULLIF(average_sampled_inventory_paise,0) period_turnover FROM gp JOIN avg_value USING(category) ORDER BY period_gmroi DESC;""",
'The average uses sampled opening and month-end balances, not a daily time-weighted inventory mean. Ratios cover the full 730-day period.','Review low stock productivity alongside seasonality, availability and ageing.'),
('stockout_attempts','Which SKUs lose the largest share of order attempts?',"""SELECT p.sku,p.category,COUNT(*) FILTER(WHERE s.status='stockout') stockout_lines,COUNT(*) attempted_lines,
 COUNT(*) FILTER(WHERE s.status='stockout')::numeric/COUNT(*) stockout_attempt_rate FROM fact_sales s JOIN dim_product p USING(product_id)
 GROUP BY p.sku,p.category HAVING COUNT(*)>=50 ORDER BY stockout_attempt_rate DESC LIMIT 50;""",
'This rate measures attempted order lines in the simulator; it is not a demand-loss estimate for a real company.','Prioritise supply reviews for sustained demand with repeated availability failures.'),
('mature_returns','How do return rates change when recent, immature orders are excluded?',"""SELECT c.channel,SUM(s.returned_qty)::numeric/NULLIF(SUM(s.fulfilled_qty),0) mature_unit_return_rate,
 SUM(s.fulfilled_qty) shipped_units FROM fact_sales s JOIN dim_channel c USING(channel_id) WHERE s.order_date<=DATE '2026-11-05' GROUP BY c.channel ORDER BY mature_unit_return_rate DESC;""",
'The simulator allows up to 25 days to return. Excluding newer orders reduces right-censoring.','Use a mature cohort to compare channel or product return rates.'),
('monthly_mix_shift','Is channel mix associated with changes in contribution?',"""WITH m AS (SELECT DATE_TRUNC('month',s.order_date)::date AS month,c.channel,SUM(net_revenue_paise) revenue_paise,SUM(contribution_paise) contribution_paise
 FROM fact_sales s JOIN dim_channel c USING(channel_id) GROUP BY 1,2)
 SELECT *,revenue_paise::numeric/NULLIF(SUM(revenue_paise) OVER(PARTITION BY month),0) revenue_share,
 contribution_paise::numeric/NULLIF(revenue_paise,0) contribution_margin FROM m ORDER BY month,channel;""",
'A greater share in a lower-contribution channel can dilute blended margin even if sales rise.','Separate mix, fees, returns and discount hypotheses before changing spend.'),
]


def build():
    out=ROOT/'database/queries';out.mkdir(parents=True,exist_ok=True)
    catalog=[]
    for i,(slug,question,sql,interpretation,action) in enumerate(QUERIES,1):
        filename=f'{i:02}_{slug}.sql';(out/filename).write_text(f'-- Business question: {question}\n-- All monetary outputs are integer paise unless a ratio is named.\n'+sql+'\n')
        catalog.append(dict(number=i,slug=slug,file=filename,question=question,interpretation=interpretation,action=action))
    (out/'catalog.json').write_text(json.dumps(catalog,indent=2))
    views=ROOT/'database/views';views.mkdir(parents=True,exist_ok=True)
    (views/'reporting.sql').write_text('''-- Aggregate independent facts before joining. Do not join sales to raw return events.
CREATE OR REPLACE VIEW vw_daily_sales AS
SELECT order_date,channel_id,warehouse_id,SUM(net_revenue_paise) net_revenue_paise,
SUM(gross_profit_paise) gross_profit_paise,SUM(contribution_paise) contribution_paise
FROM fact_sales GROUP BY order_date,channel_id,warehouse_id;
CREATE OR REPLACE VIEW vw_latest_inventory AS
SELECT * FROM fact_inventory_snapshot WHERE snapshot_date=(SELECT MAX(snapshot_date) FROM fact_inventory_snapshot);
''')


if __name__=='__main__':build()
