# RetailIQ business case study

All findings below are calculated from a deterministic **synthetic** retailer. No realised business improvement or Bene Kleed company finding is claimed. Observation: 1 Dec 2024–30 Nov 2026. Amounts exclude tax; refunds are observed through the extract cutoff and attributed to original orders.

## Executive context

The complete simulation produced **INR 181,225,300.14 net revenue**, **INR 87,542,507.14 gross profit** and **INR 52,999,081.49 contribution**. There are 90,334 fulfilled orders and 168,467 shipped units. Contribution excludes fixed overhead and acquisition advertising costs.

## 1. Revenue growth can conceal margin dilution

**Problem.** Growing sales do not automatically improve stock productivity or contribution economics.

**Evidence and method.** Compare the final three calendar months (Sep–Nov 2026) with Jun–Aug 2026 using the enriched sales fact. These calendar windows have 91 and 92 days respectively; they differ from the web dashboard's default equal-length prior-period comparison.

**Calculated finding.** Net revenue changed from INR 21,344,955.41 to INR 30,059,370.16, **40.8%**. Contribution changed from INR 5,628,509.58 to INR 6,583,593.08, **17.0%**. Contribution margin changed from **26.4% to 21.9%**.

**Root-cause interpretation.** The simulation deliberately increases marketplace mix and discount depth late in the period. The accounting decomposition measures the association of channel mix, fees, discounts and returns. It does not isolate a causal promotion effect.

**Action.** Review channel mix and promotion economics before pursuing volume growth. Use the profitability bridge and `32_monthly_mix_shift.sql`.

**Impact and limits.** This is an observed synthetic comparison. No incremental profit uplift is asserted. Returns on the final recent orders remain immature.

## 2. Old receipt layers hold material working capital

**Problem.** Stock that was received months ago can be hidden by a large headline inventory balance.

**Dataset and method.** Remaining FIFO receipt layers and SKU/warehouse snapshot at 30 Nov 2026. Original receipt age is preserved on resalable returns.

**Calculated finding.** Inventory cost is **INR 28,600,706.00**. Layers older than 90 days hold **INR 17,934,842.00**, or **62.7%** of stock cost. The narrower dead-stock rule (>180 days old and zero shipped demand in 90 days) flags **INR 7,016,626.00**.

**Root-cause interpretation.** Certain simulated styles have deliberately weak demand and excessive opening stock. The receipt ledger, rather than product launch date, supports this conclusion.

**Action.** Pause procurement for these positions. Inspect size-level transfer demand and model a controlled clearance after reviewing contribution.

**Impact and limits.** INR 17,934,842.00 is the cost exposed, not expected recovered cash. There is no assumed clearance price or claimed working-capital release.

| SKU | Warehouse | Stock units | Units >180d | Capital >90d at cost |
|---|---|---:|---:|---:|
| RQ-0608-S-BL | Bengaluru FC | 64 | 64 | INR 94,016.00 |
| RQ-0608-S-NA | Mumbai FC | 63 | 63 | INR 91,350.00 |
| RQ-0608-XS-OL | Bengaluru FC | 62 | 62 | INR 90,148.00 |
| RQ-0608-XS-OL | Mumbai FC | 61 | 61 | INR 88,694.00 |
| RQ-0608-XL-OL | Mumbai FC | 63 | 63 | INR 88,515.00 |
| RQ-0608-XL-IV | Delhi FC | 59 | 59 | INR 87,674.00 |
| RQ-0608-XL-IV | Mumbai FC | 57 | 57 | INR 84,702.00 |
| RQ-0608-L-IV | Bengaluru FC | 58 | 58 | INR 83,984.00 |

## 3. Replenishment must account for lead time and inbound supply

**Problem.** Positive stock is insufficient if it will run out before a receipt arrives.

**Method.** Compare on-hand cover from 90 calendar days of shipped demand with supplier lead time. Suggested orders target lead+7 review days plus safety stock, subtract outstanding POs and round to MOQ.

**Calculated finding.** **211 SKU/warehouse positions**, spanning **180 distinct SKUs**, have cover below lead time at the final snapshot. Total suggested replenishment across all positions is **5,496 units**. Critical positions with an existing sufficient PO can have zero suggested new order.

**Action.** Review inbound dates before issuing more orders, then prioritise high-demand positions. Inspect `14_reorder_plan.sql` and the inventory drawer for source quantities.

**Impact and limits.** No lost-sales recovery is monetised. Demand is fulfilled-sales based and can be understated by stockouts. Lead-time uncertainty, cash constraints and transport are not optimised.

## 4. The channel with more revenue may have weaker contribution

**Problem.** Channel-specific costs and returns can erase a reported sales win.

**Method.** Aggregate line-level retained revenue and contribution by channel for Sep–Nov 2026. Fees use pre-return net sales and remain payable after returns.

**Calculated finding.** Retail Stores has **47.6%** contribution margin; Value Marketplace has **-23.0%**. Fashion Marketplace has INR 10,439,200.02 net revenue, **-8.5%** contribution margin and **17.7%** observed unit returns in that window.

**Action.** Review fee terms and discount depth before allocating more acquisition spend. Use mature return cohorts to reduce comparison bias.

**Explicit scenario.** A **1 percentage-point reduction in Fashion Marketplace's contracted fee rate** on the same pre-return net-sales base would add **INR 126,737.29** contribution over the selected window. Calculation = 0.01 × INR 12,673,728.76. This assumes unchanged volume, prices, discounting, refund behaviour and other costs. It is arithmetic sensitivity, not a negotiated fee saving or forecast.

## 5. SKU return signals need enough volume and maturity

**Problem.** A high-selling product can create avoidable return and handling cost.

**Method.** Rank full-period SKUs by observed unit return rate, requiring at least 100 shipped units.

**Calculated finding.** **RQ-0306-L-NA** has **30.6%** unit returns on **173** shipped units and INR 190,802.88 retained revenue.

**Hypothesis.** Fit and size-guide issues are candidates, supported by the simulator's return-reason distribution. A high return rate alone does not prove poor quality or identify a supplier fault.

**Action.** Inspect reason codes, size-level rates, fulfilment accuracy and mature cohorts before changing the product or promotion.

**Impact and limits.** No prevented-return rate is assumed, so no invented savings estimate is shown. Customer behaviour and test interventions would be needed for a causal impact estimate.

## 6. Targets require a join at the correct grain

**Problem.** Joining monthly targets to individual sales lines can inflate the planned amount and create false misses.

**Method.** Aggregate actuals independently to month/channel/category/warehouse, then left-join the target fact and sum categories.

**Calculated finding.** **T-shirts** has the lowest signed full-period category variance: actual **INR 16,565,847.91**, plan **INR 29,133,565.20**, variance **INR -12,567,717.29**.

**Action.** Inspect supply constraints and regional/category demand before raising procurement. Plans are ex-ante simulated assumptions, not actual company budgets.

**Impact and limits.** Variance is calculated, but closing that variance is not a guaranteed achievable outcome. The current target allocation is even within each month.

## 7. Forecast improvements must survive a chronological test

**Problem.** An attractive fitted curve can hide future-data leakage.

**Method.** Compare 7-day seasonal naive and calendar-feature ridge regression. Select on 28 pre-test days; evaluate once on 6 Oct–30 Nov 2026. Final 30-day forecasts refit the selected method through the cutoff.

**Calculated finding.** The unweighted mean category test WAPE is **31.0%** for validation-selected methods versus **43.3%** for the naive baseline. These are averages of category WAPEs, not aggregate business WAPE. MAE/WAPE and full daily backtests are exported for each category.

**Action.** Use the category forecast as an additional supply-planning check while keeping sparse SKU reorder quantities based on observable demand and supplier commitments.

**Impact and limits.** Synthetic test accuracy is not production accuracy. Descriptive residual ranges are not calibrated confidence intervals, and forecasts do not guarantee availability or revenue.

## Reproducibility and audit

Findings are generated by `scripts/build_case_study.py` from the cleaned analytical files. SQL outputs live in `database/outputs`; controls live in `docs/validation`. Financial bridges reconcile in integer paise. No report states that a real business realised any of the suggested improvements.
