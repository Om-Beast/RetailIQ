# Excel deliverables and refresh

Open `reports/excel/RetailIQ_Business_Analytics.xlsx` in Excel 365/2021 or later. Monetary cells in this workbook are **INR**, converted from integer-paise source values by dividing by 100. MIS extracts retain explicitly named `_paise` columns.

The workbook has 14 sheets with live SUMIFS, COUNTIFS, XLOOKUP, INDEX/MATCH, IF, IFERROR, EDATE, structured table references, conditional formatting, a validated channel selector and editable charts. The `Reconciliation` sheet compares seven workbook totals with independent Python controls. In the authoring runtime, changing Sales Source!C6 by INR 100 changes net revenue by INR 100; the original value is restored before export.

Source tables are intentionally aggregated for a memory-limited laptop. `Sales Source` is day/channel, where a distinct order appears in exactly one channel/date and can safely be added across those source rows. Full line-level data remains in CSV/PostgreSQL. `Monthly Source` is month/channel. SKU and inventory analyses keep all 1,280 SKUs and all 3,840 warehouse positions.

Native Excel PivotTables, PivotCharts and Power Query connections **are not embedded**. The deliverable contains Excel tables, scalar formulas, summaries and regular native charts. The following setup creates the native features in a genuine Excel installation:

1. Select the `SalesSource` table on Sales Source. Insert > PivotTable > New Worksheet. Rows: Date, grouped into months/years; Columns: Channel; Values: sum Net revenue, sum Gross profit, sum Contribution. Format currency in INR.
2. Add a regular slicer for Channel and a Date timeline. Insert > PivotChart > Clustered Column to compare channels or Line for monthly revenue. This newly created chart is a PivotChart; the supplied charts are regular charts.
3. For SKU analysis, create a PivotTable from `SKUPerformance`. Rows: Category > SKU; Values: sum Revenue, sum Gross profit, sum Units, sum Returns. Compute return rate as total Returns / total Units, rather than averaging row rates. Use Power Pivot measures for ratios if working in the Data Model.
4. For inventory, use `InventoryAgeing`. Rows: Warehouse > SKU; Values: On hand, Stock value, Capital >90d and Suggested order. Inventory is the final snapshot; never combine multiple stock dates by summing balances.
5. For native Power Query, Data > Get Data > From File > From Text/CSV; import the supplied cleaned fact and dimension CSVs. Set identifier/paise/quantity fields to Whole Number and ISO date columns to Date. Use UTF-8 and explicit locale. Merge dimensions many-to-one; aggregate return facts by line_id before merging, or use the already enriched fact_sales file without merging returns again.
6. Load queries as connection-only or to the Data Model. Set the parameter/path to your local `data/processed` directory. Data > Refresh All refreshes only the connections you actually created. The supplied workbook has no fake refresh button or connection.

Eight independent MIS workbooks and corresponding CSVs are in `reports/mis`. Each has typed values, a named table, extract cutoff and suitable formats. The main workbook is designed for formula demonstration and interactive review; the MIS files are reproducible snapshots of the pipeline outputs.

`python scripts/build_reports.py` is the tested automatic builder in the provided authoring environment. It uses Python orchestration and the installed `@oai/artifact-tool` runtime. That runtime is not available from public npm, so **fresh automated XLSX generation on an ordinary WSL installation requires manual setup or an alternative local Excel writer**. The included workbooks themselves open normally on Windows. Python analytics and CSV MIS generation have no dependency on that authoring runtime and run locally with the supplied requirements. Do not claim that a clean Windows installation can regenerate XLSX with the current script alone.

The exported files are inspected for formula/currency correctness and errors; actual Microsoft Excel Desktop recalculation and native connection behaviour were not available for testing here. XLOOKUP requires a compatible Excel version. Use the demonstrated INDEX/MATCH equivalent on older Excel.
