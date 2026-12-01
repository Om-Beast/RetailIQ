# Business definitions and analytical contract

RetailIQ represents a fictional fashion retailer. The generator is the only business-data source, with fixed seed **42727**. This is an independent portfolio project, with no Bene Kleed affiliation or confidential data. All findings refer to the simulation.

The observation period is **1 Dec 2024 to 30 Nov 2026**, 730 calendar days. Dates use calendar days without a timezone-dependent clock. Money remains **integer INR paise** through ETL, SQL, API and web calculations. Excel converts money into INR. Display formatting never changes the underlying currency amount.

| Measure | Definition | Important boundary |
|---|---|---|
| Gross sales | Fulfilled quantity × list price | Cancellations and stockout attempts contribute zero |
| Discount | Rounded line-level discount on gross | No further discount subtraction after net sales |
| Net sales | Gross − discounts | Before refunds |
| Net revenue | Net sales − observed refunds | Refunds attributed to original order date |
| Net COGS | Fulfilled units × unit cost − resalable returned units × unit cost | Non-resalable returns retain their COGS expense |
| Gross profit | Net revenue − net COGS | Excludes channel, logistics and fixed operating costs |
| Contribution | Gross profit − channel fees − outbound shipping − return handling | Excludes overhead, advertising acquisition spend and tax |
| Gross margin | Gross profit / net revenue | Undefined if denominator is zero |
| Contribution margin | Contribution / net revenue | Can be negative |
| Orders | Distinct order_id where any selected line is fulfilled | Recalculate in every filter context; category counts do not add |
| Units shipped | Sum fulfilled_qty | Before return deduction |
| Net units | Fulfilled − returned units | Partial returns subtract only units actually returned |
| Unit return rate | Returned units / units shipped | Recent orders have immature returns |
| AOV | Net revenue / distinct fulfilled orders | Return-adjusted; not original checkout basket value |
| MoM / YoY | Current period / matched prior period − 1 | API/web equal-length prior period is distinct from the explicitly labelled latest-month change in summary.json; SQL/PBI monthly calculations use calendar months |
| Target achievement | Return-adjusted revenue / planned net revenue | Monthly targets prorated by selected calendar days |
| Stock value | On-hand units × fixed SKU unit cost | Point-in-time balance, never a sum of monthly stock balances |
| Available stock | On hand − reserved | Reserved is zero in this simulation; no reservation-process claim |
| Inventory position | Available stock + outstanding purchase orders | Open POs include future receipts; quantity alone does not guarantee timely supply |
| Stock age | Cutoff − original receipt date for remaining FIFO layers | Returns preserve original receipt age; no product-launch-date proxy |
| Aged capital | Cost of remaining units older than 90 days | Cost exposure, not estimated recoverable cash |
| Dead stock | Units >180 days old where SKU/warehouse shipped zero units in last 90 days | Not every unit older than 180 days is dead stock |
| Slow-moving / overstock | Stock >180 days old and more than 180 days of cover, including zero-demand positions | Business screening rule, not an accounting impairment decision |
| Gross unit sell-through | Shipped units / (opening + receipts + resalable returns) | Full-period SQL implementation; returned units can re-enter supply |
| Mean demand μ | Shipped units in 90 calendar days / 90 | Zero-sales days included; observed demand is censored by stockouts |
| Daily standard deviation σ | √(Σ daily units² / 90 − μ²) | Population variance across all 90 calendar days |
| Safety stock SS | ceil(z × σ × √(L + R)) | z = 1.65, approximate 95% normal service factor; L lead days; R = 7 review days |
| Reorder point ROP | ceil(μ × L + SS) | Lead-time demand threshold |
| Suggested order Q | MOQ × ceil(max(0, μ × (L + R) + SS − inventory position) / MOQ) | Periodic-review target, rounded to supplier MOQ; distinct from ROP |
| Days / weeks of cover | On hand / μ; divide days by 7 | Undefined with no observed demand; shown as No demand |
| Period inventory turnover | Period net COGS / mean sampled inventory cost | Opening/month-end sampled mean; not daily time weighted |
| Period GMROI | Period gross profit / mean sampled inventory cost | All-channel numerator because stock is shared; not annualised |
| Historical customer value | Net revenue observed in selected history | No predictive CLV or customer adoption claim |

Variables and units: μ is units/day, σ is units/day, L and R are calendar days, z is dimensionless, SS/ROP/Q/MOQ are units. Costs are paise in analytical storage and INR in the main Excel workbook. The square-root safety-stock expression assumes independent day-to-day demand and fixed lead time; it is a planning approximation. Supply delays, intermittent demand and censored sales require human review.

The simulator retains every attempted order line. Stockout rates describe attempted lines within this fictional system. They are not inferred lost demand from a real company. Shipping is charged **per fulfilled line** as a simplified allocated logistics cost; channel fees are contracted percentages of pre-return net sales and are not refunded. There is no GST ledger, payment settlement reconciliation, per-order shipping optimisation or fixed-overhead accounting.

Returns occur 4–25 days after shipment. Final recent orders have fewer observed returns; the `mature_returns.sql` query uses orders through 5 Nov 2026 to compare channels at full simulated maturity. The analytical ledger is an **order-cohort, as-of-extract** view, not a return-event-date cash-flow statement. Future returns are not pre-recognised.

Inventory is simulated at daily event level but snapshots are opening-day end and month ends. The UI selects the latest available snapshot on or before the chosen end date and states it explicitly. Inventory date-start and channel filters do not change shared stock or the trailing 90-day demand basis. Movement views use complete overlapping calendar months. The full event ledger remains available for precise reconciliation.

RFM quintile scores use average percentile ranks in Python/TypeScript. SQL NTILE has deterministic customer-ID tie breaks and can split tied values. Action segments are separate business rules: Champions (recency≤45 days, orders≥8), Loyal (≤120 days, ≥5), At risk (>120 days, ≥3), New (one order, ≤60 days), Hibernating (>240 days), otherwise Potential. Order-window changes legitimately change segments.

Recommendations are deterministic review rules. Critical means cover below supplier lead time with positive demand; replenishment actions also require a positive suggested order. Other rules flag >24% unit returns with ≥100 shipped units, aged overstock and channel contribution below 12%. Capital amounts indicate stock cost exposed, never realised improvement or expected savings.

Forecasts compare a 7-day seasonal naive model with ridge regression on known calendar features. Model choice uses 28 pre-test validation days; the final 56 days are untouched for evaluation. Final future forecasts refit the selected method on all history through the cutoff. Forecasting operates at category level because individual SKU histories are sparse. Descriptive validation-residual ranges are not calibrated confidence intervals. Reorder quantities remain grounded in observed SKU demand; category forecasts are an additional review signal.
