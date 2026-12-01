# Power BI model and assembly

This is a Power BI implementation package. No PBIX/PBIP or Desktop execution is claimed. Data files, DAX, M, theme and page designs are supplied; Microsoft Power BI Desktop assembly remains manual.

1. Open Power BI Desktop on Windows. Get Data > Blank Query. Create a Text parameter `DataFolder` ending in a slash, pointing at this package's `data/` directory.
2. Paste the function from `PowerQuery.m` into a query named `LoadRetailCsv`. Disable its load. Create one query per supplied dimension and fact with `= LoadRetailCsv("dim_product")`, etc. Load `inventory_analysis`, `customer_rfm`, forecast tables and cohorts similarly.
3. Create `dim_category` and `fact_sales_targets_daily` using the separate M blocks. Disable loading the monthly target query. The daily allocation prevents duplication and supports partial-month slicers.
4. Set all date columns to Date. Use the contiguous `dim_date` table; mark `date_key` as the date column. Disable Auto date/time. Limit report slicers to 1 Dec 2024–30 Nov 2026; the dimension extends beyond that range for receipt and PO dates.
5. Create the relationships below with **single-direction filtering from the dimension to the fact**. Never use bidirectional fact-to-fact filtering.

| One side | Many side | State |
|---|---|---|
| dim_date[date_key] | fact_sales[order_date] | Active |
| dim_date[date_key] | fact_returns[order_date] | Active, cohort attribution |
| dim_date[date_key] | fact_returns[return_date] | Inactive; use USERELATIONSHIP for refund-event cash timing |
| dim_date[date_key] | fact_inventory_snapshot[snapshot_date] | Active; use semi-additive measures |
| dim_date[date_key] | fact_inventory_movements[movement_date] | Active |
| dim_date[date_key] | fact_purchase_orders[ordered_date] | Active |
| dim_date[date_key] | fact_sales_targets_daily[date_key] | Active |
| dim_product[product_id] | sales, returns, inventory snapshots, movements, POs, inventory_analysis product_id | Active |
| dim_customer[customer_id] | fact_sales[customer_id] | Active |
| dim_channel[channel_id] | sales, returns, daily targets channel_id | Active |
| dim_warehouse[warehouse_id] | all operational facts and inventory_analysis warehouse_id | Active |
| dim_supplier[supplier_id] | dim_product[supplier_id] | Active; filters POs through the product dimension |
| dim_supplier[supplier_id] | fact_purchase_orders[supplier_id] | Inactive alternate role; do not create a second active supplier-to-PO path |
| dim_promotion[promotion_id] | fact_sales[promotion_id] | Active |
| dim_category[category] | dim_product[category], daily targets category | Active |

There is no relationship from `fact_sales` to `fact_returns`: returned values are already aggregated into each sales line. Use raw returns for reasons and event-date analysis. Supplier-to-product is a small, intentional snowflake. The direct supplier-to-PO relationship remains inactive because supplier -> product -> PO is already an active path. Product SKU selections do not filter category-level targets; disable target visuals on SKU drill-through pages or state that targets apply to the whole category.

6. Create each measure in `measures.dax` separately; the file is a measure library, not a single DAX query. Format money as INR, rates as percentages and counts as integers. `Snapshot Date` is a date format. Classic DATEADD measures need a contiguous date selection.
7. Import `theme.json` via View > Themes > Browse. Build pages according to `PAGES.md`. Set 1440 × 900 custom canvas and a restrained white/navy/emerald design.
8. Verify total Net Revenue = INR **181,225,300.14**, Contribution = INR **52,999,081.49**, Stock Value = INR **28,600,706.00**, and Aged Capital >90d = INR **17,934,842.00** against `data/processed/summary.json` in the repository. These are generated synthetic findings, not a real brand's performance.
9. Verify category/channel/warehouse slices against the web dashboard for identical dates. Distinct orders must be recalculated in context; do not sum category order counts. Ratios divide aggregate numerators by aggregate denominators.
10. Save your genuine `.pbix` using Power BI Desktop. No fake native report is included.

Inventory_analysis and customer_rfm are fixed-cutoff analytical tables. Label 30 Nov 2026 explicitly. The observed-sales reorder rule is deliberately separate from the category forecast. GMROI and turnover use mean sampled opening/month-end values and cover the selected period; no daily time-weighted or annualised claim is implied.

Forecast and cohort tables are analytical outputs. Add dedicated date/category relationships only when the intended grain and visual are clear; keep them disconnected initially and use their own slicers. Use `dim_category` with TREATAS for disconnected forecasting comparisons if needed.
