"""Generate a calculation-backed case study and recruiter narratives."""
from pathlib import Path
import json
import pandas as pd
from analytics.metrics import load_sales,kpis,group_sales

ROOT=Path(__file__).resolve().parents[1]


def money(p):return f'INR {p/100:,.2f}'


def build():
    p=ROOT/'data/processed';s=load_sales(ROOT);summary=json.loads((p/'summary.json').read_text());inv=pd.read_csv(p/'inventory_analysis.csv');scores=pd.read_csv(p/'forecast_scores.csv')
    current=s[s.order_date.between('2026-09-01','2026-11-30')];previous=s[s.order_date.between('2026-06-01','2026-08-31')]
    k=kpis(current);pk=kpis(previous);ch=group_sales(current,['channel_id','channel']);worst=ch.sort_values('contribution_margin').iloc[0];best=ch.sort_values('contribution_margin',ascending=False).iloc[0]
    marketplace=current[current.channel_id.eq(2)];mk=kpis(marketplace);fee_scenario=round(marketplace.net_sales_paise.sum()*.01)
    capital=int(inv.aged_capital_paise.sum());dead=int(inv.dead_stock_value_paise.sum());critical=inv[inv.priority.eq('Critical')];top=inv.sort_values('aged_capital_paise',ascending=False).head(8)
    product=pd.read_csv(p/'product_analysis.csv');returns=product[product.units.ge(100)].sort_values('return_rate',ascending=False).iloc[0]
    target=pd.read_csv(ROOT/'reports/mis/target_vs_actual.csv');category=target.groupby('category')[['actual_revenue_paise','target_revenue_paise','variance_paise']].sum().sort_values('variance_paise');variance=category.iloc[0]
    selected=scores[scores.selected];naive=scores[scores.model.eq('Seasonal naive')]
    report=f'''# RetailIQ business case study

All findings below are calculated from a deterministic **synthetic** retailer. No realised business improvement or Bene Kleed company finding is claimed. Observation: 1 Dec 2024–30 Nov 2026. Amounts exclude tax; refunds are observed through the extract cutoff and attributed to original orders.

## Executive context

The complete simulation produced **{money(summary['kpis']['net_revenue_paise'])} net revenue**, **{money(summary['kpis']['gross_profit_paise'])} gross profit** and **{money(summary['kpis']['contribution_paise'])} contribution**. There are {summary['kpis']['orders']:,} fulfilled orders and {summary['kpis']['units_sold']:,} shipped units. Contribution excludes fixed overhead and acquisition advertising costs.

## 1. Revenue growth can conceal margin dilution

**Problem.** Growing sales do not automatically improve stock productivity or contribution economics.

**Evidence and method.** Compare the final three calendar months (Sep–Nov 2026) with Jun–Aug 2026 using the enriched sales fact. These calendar windows have 91 and 92 days respectively; they differ from the web dashboard's default equal-length prior-period comparison.

**Calculated finding.** Net revenue changed from {money(pk['net_revenue_paise'])} to {money(k['net_revenue_paise'])}, **{k['net_revenue_paise']/pk['net_revenue_paise']-1:.1%}**. Contribution changed from {money(pk['contribution_paise'])} to {money(k['contribution_paise'])}, **{k['contribution_paise']/pk['contribution_paise']-1:.1%}**. Contribution margin changed from **{pk['contribution_margin']:.1%} to {k['contribution_margin']:.1%}**.

**Root-cause interpretation.** The simulation deliberately increases marketplace mix and discount depth late in the period. The accounting decomposition measures the association of channel mix, fees, discounts and returns. It does not isolate a causal promotion effect.

**Action.** Review channel mix and promotion economics before pursuing volume growth. Use the profitability bridge and `32_monthly_mix_shift.sql`.

**Impact and limits.** This is an observed synthetic comparison. No incremental profit uplift is asserted. Returns on the final recent orders remain immature.

## 2. Old receipt layers hold material working capital

**Problem.** Stock that was received months ago can be hidden by a large headline inventory balance.

**Dataset and method.** Remaining FIFO receipt layers and SKU/warehouse snapshot at 30 Nov 2026. Original receipt age is preserved on resalable returns.

**Calculated finding.** Inventory cost is **{money(summary['inventory']['value_paise'])}**. Layers older than 90 days hold **{money(capital)}**, or **{capital/summary['inventory']['value_paise']:.1%}** of stock cost. The narrower dead-stock rule (>180 days old and zero shipped demand in 90 days) flags **{money(dead)}**.

**Root-cause interpretation.** Certain simulated styles have deliberately weak demand and excessive opening stock. The receipt ledger, rather than product launch date, supports this conclusion.

**Action.** Pause procurement for these positions. Inspect size-level transfer demand and model a controlled clearance after reviewing contribution.

**Impact and limits.** {money(capital)} is the cost exposed, not expected recovered cash. There is no assumed clearance price or claimed working-capital release.

| SKU | Warehouse | Stock units | Units >180d | Capital >90d at cost |
|---|---|---:|---:|---:|
'''
    for r in top.itertuples():report+=f'| {r.sku} | {r.warehouse} | {r.on_hand_qty:,} | {r.age_180_plus:,} | {money(r.aged_capital_paise)} |\n'
    report+=f'''
## 3. Replenishment must account for lead time and inbound supply

**Problem.** Positive stock is insufficient if it will run out before a receipt arrives.

**Method.** Compare on-hand cover from 90 calendar days of shipped demand with supplier lead time. Suggested orders target lead+7 review days plus safety stock, subtract outstanding POs and round to MOQ.

**Calculated finding.** **{len(critical):,} SKU/warehouse positions**, spanning **{critical.product_id.nunique():,} distinct SKUs**, have cover below lead time at the final snapshot. Total suggested replenishment across all positions is **{int(inv.suggested_reorder_qty.sum()):,} units**. Critical positions with an existing sufficient PO can have zero suggested new order.

**Action.** Review inbound dates before issuing more orders, then prioritise high-demand positions. Inspect `14_reorder_plan.sql` and the inventory drawer for source quantities.

**Impact and limits.** No lost-sales recovery is monetised. Demand is fulfilled-sales based and can be understated by stockouts. Lead-time uncertainty, cash constraints and transport are not optimised.

## 4. The channel with more revenue may have weaker contribution

**Problem.** Channel-specific costs and returns can erase a reported sales win.

**Method.** Aggregate line-level retained revenue and contribution by channel for Sep–Nov 2026. Fees use pre-return net sales and remain payable after returns.

**Calculated finding.** {best.channel} has **{best.contribution_margin:.1%}** contribution margin; {worst.channel} has **{worst.contribution_margin:.1%}**. Fashion Marketplace has {money(mk['net_revenue_paise'])} net revenue, **{mk['contribution_margin']:.1%}** contribution margin and **{mk['return_rate']:.1%}** observed unit returns in that window.

**Action.** Review fee terms and discount depth before allocating more acquisition spend. Use mature return cohorts to reduce comparison bias.

**Explicit scenario.** A **1 percentage-point reduction in Fashion Marketplace's contracted fee rate** on the same pre-return net-sales base would add **{money(fee_scenario)}** contribution over the selected window. Calculation = 0.01 × {money(marketplace.net_sales_paise.sum())}. This assumes unchanged volume, prices, discounting, refund behaviour and other costs. It is arithmetic sensitivity, not a negotiated fee saving or forecast.

## 5. SKU return signals need enough volume and maturity

**Problem.** A high-selling product can create avoidable return and handling cost.

**Method.** Rank full-period SKUs by observed unit return rate, requiring at least 100 shipped units.

**Calculated finding.** **{returns.sku}** has **{returns.return_rate:.1%}** unit returns on **{int(returns.units):,}** shipped units and {money(returns.net_revenue_paise)} retained revenue.

**Hypothesis.** Fit and size-guide issues are candidates, supported by the simulator's return-reason distribution. A high return rate alone does not prove poor quality or identify a supplier fault.

**Action.** Inspect reason codes, size-level rates, fulfilment accuracy and mature cohorts before changing the product or promotion.

**Impact and limits.** No prevented-return rate is assumed, so no invented savings estimate is shown. Customer behaviour and test interventions would be needed for a causal impact estimate.

## 6. Targets require a join at the correct grain

**Problem.** Joining monthly targets to individual sales lines can inflate the planned amount and create false misses.

**Method.** Aggregate actuals independently to month/channel/category/warehouse, then left-join the target fact and sum categories.

**Calculated finding.** **{category.index[0]}** has the lowest signed full-period category variance: actual **{money(variance.actual_revenue_paise)}**, plan **{money(variance.target_revenue_paise)}**, variance **{money(variance.variance_paise)}**.

**Action.** Inspect supply constraints and regional/category demand before raising procurement. Plans are ex-ante simulated assumptions, not actual company budgets.

**Impact and limits.** Variance is calculated, but closing that variance is not a guaranteed achievable outcome. The current target allocation is even within each month.

## 7. Forecast improvements must survive a chronological test

**Problem.** An attractive fitted curve can hide future-data leakage.

**Method.** Compare 7-day seasonal naive and calendar-feature ridge regression. Select on 28 pre-test days; evaluate once on 6 Oct–30 Nov 2026. Final 30-day forecasts refit the selected method through the cutoff.

**Calculated finding.** The unweighted mean category test WAPE is **{selected.wape.mean():.1%}** for validation-selected methods versus **{naive.wape.mean():.1%}** for the naive baseline. These are averages of category WAPEs, not aggregate business WAPE. MAE/WAPE and full daily backtests are exported for each category.

**Action.** Use the category forecast as an additional supply-planning check while keeping sparse SKU reorder quantities based on observable demand and supplier commitments.

**Impact and limits.** Synthetic test accuracy is not production accuracy. Descriptive residual ranges are not calibrated confidence intervals, and forecasts do not guarantee availability or revenue.

## Reproducibility and audit

Findings are generated by `scripts/build_case_study.py` from the cleaned analytical files. SQL outputs live in `database/outputs`; controls live in `docs/validation`. Financial bridges reconcile in integer paise. No report states that a real business realised any of the suggested improvements.
'''
    out=ROOT/'docs/business-case-study';out.mkdir(parents=True,exist_ok=True);(out/'CASE_STUDY.md').write_text(report)
    recruiter=ROOT/'docs/recruiter-pack';recruiter.mkdir(parents=True,exist_ok=True)
    recruiter.joinpath('EXECUTIVE_SUMMARY.md').write_text(f'''# Executive project summary

RetailIQ connects fashion retail sales, supply and return-adjusted profitability in a reproducible portfolio platform. Its synthetic dataset contains 155,069 order lines, 12,000 customer records and 1,280 SKUs across four channels and three warehouses over 24 months.

The complete dataset produces {money(summary['kpis']['net_revenue_paise'])} net revenue and {money(summary['kpis']['contribution_paise'])} contribution. At the final cutoff, {money(capital)} of stock cost is older than 90 days, and {len(critical)} SKU/warehouse positions have cover below lead time. These are simulated findings, not actual retailer outcomes.

Management can compare channels after returns and fees, inspect ageing original receipt layers, review MOQ-rounded replenishment suggestions and trace every recommendation to a calculation. Thirty-two PostgreSQL analyses, eight MIS reports, a formula-based Excel workbook and a Power BI implementation package support technical review.

Verification includes accounting and stock controls, SQL execution in embedded PostgreSQL, frontend/API filter checks and workbook reconciliation. Power BI Desktop assembly, native Excel pivots and public GitHub publication require the documented manual steps. A static web deployment is separate from a hosted Python backend.
''')
    recruiter.joinpath('RESUME_BULLETS.md').write_text('''# Resume bullets

- Built RetailIQ, a fashion retail analytics platform spanning **155,069 synthetic order lines, 12,000 customer records, 1,280 SKUs and 24 months**, with SQL analysis, a React/TypeScript dashboard and FastAPI endpoints.
- Implemented **FIFO receipt-layer ageing, return-adjusted contribution analysis, RFM/cohort reporting and MOQ-based replenishment**, with **32 executable PostgreSQL analyses** and audited handling of **268 controlled data-quality exceptions**.
- Developed a **14-sheet Excel analysis workbook**, **8 MIS reports**, Power BI-ready datasets/DAX/M assets and chronological category-forecast backtests, supported by financial and per-position inventory reconciliation.

Use only after studying the actual implementation. Do not add real-company business impact, predictive CLV, native PBIX delivery or adoption claims. Native Excel pivot and Power BI assembly remain documented manual steps.
''')
    recruiter.joinpath('DEMO_SCRIPTS.md').write_text('''# Recruiter explanation scripts

## Two-minute product demonstration

0:00–0:20 — “RetailIQ is an independent portfolio project for a fictional fashion retailer. I generated linked order, stock, supplier and return data so the decisions are reproducible.” Open Overview, point to the fixed extract cutoff and synthetic-data label.

0:20–0:45 — Compare channels. Choose Fashion Marketplace and show revenue alongside contribution. Explain that discounts, fees and returns can produce sales growth with poor retained economics.

0:45–1:15 — Reset filters and open Inventory. Show aged capital and a SKU/warehouse row. Open details to explain original receipt age, 90-day demand, lead time, existing POs and the suggested MOQ order.

1:15–1:40 — Open Decision Intelligence. Select an action and show its evidence and assumptions. A capital figure is cost exposure, not promised cash savings.

1:40–2:00 — Open Data Quality, then MIS Reports. Explain the controlled exceptions, zero-variance stock/financial controls and the actual downloadable Excel report. State that native Power BI and Excel pivot assembly are documented separately.

## Three-minute technical explanation

0:00–0:35 — State table grains and the synthetic-data seed. Explain why one order can have multiple lines and why product count differs from active sold SKUs.

0:35–1:05 — Follow ETL: preserve raw files, log controlled errors, recover from a trusted source, aggregate partial returns once and calculate integer-paise financial fields. A genuine unknown key would be quarantined.

1:05–1:35 — Show PostgreSQL DDL and two SQL outputs. Explain dimension-to-fact joins, independent fact aggregation and distinct orders. SQL runs in embedded PostgreSQL; the demo backend can use SQLite.

1:35–2:05 — Explain FIFO stock movements and reorder calculations with units. Opening + receipts + resalable returns − shipments must equal closing stock for every position.

2:05–2:35 — Show chronological forecasting: validation before the final test, MAE and WAPE, category-level prediction, no causal impact claim. Reorder suggestions remain based on observable SKU demand.

2:35–3:00 — Explain the frontend static extract, FastAPI filters/pagination, workbook controls and manual native BI limits. End with one specific improvement you would validate using real retail data.

## Thirty-second HR explanation

“I built RetailIQ to show how I approach a retail business problem from data to a decision. It connects sales, returns, costs and inventory for a fictional fashion retailer. My strongest work is receipt-based stock ageing, margin reconciliation and explainable replenishment recommendations. I also created SQL analyses, Excel MIS reports and Power BI-ready assets. I can demonstrate the calculations and explain both the findings and their limitations.”
''')
    recruiter.joinpath('LINKEDIN_POST.md').write_text('''# LinkedIn project announcement draft

I built RetailIQ, a fashion retail analytics portfolio project focused on the decisions behind the dashboard.

Using a reproducible synthetic dataset with 155,069 order lines, 12,000 customer records and 1,280 SKUs, I explored return-adjusted channel profitability, FIFO inventory ageing, replenishment, customer cohorts and demand forecasting.

The project includes a React/TypeScript dashboard, FastAPI APIs, 32 PostgreSQL analyses, a formula-based Excel workbook, eight MIS reports and Power BI-ready DAX/Power Query assets. I paid particular attention to grain, financial reconciliation and explaining the assumptions behind each recommendation.

This is an independent project using fictional business data. It does not represent Bene Kleed or claim real-world business improvements. Native Power BI assembly and Excel PivotTables are documented manual steps.

Screenshots and source: add the verified final project links from the delivery note before posting.

#BusinessAnalytics #RetailAnalytics #SQL #Excel #PowerBI #DataAnalytics
''')


if __name__=='__main__':build()
