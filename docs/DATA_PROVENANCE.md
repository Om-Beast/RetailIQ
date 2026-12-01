# Data provenance and simulation design

All business data is synthetic and generated locally by `pipelines/generate.py`, fixed NumPy seed 42727. There are no public-dataset licensing dependencies, real brand transactions or personal customer records. Customer labels are anonymous synthetic IDs. Source code is MIT licensed.

The generated dataset contains 92,000 attempted orders, 155,069 order lines, 12,000 customer dimension rows, 1,280 SKUs, 8 categories, 4 channels, 3 warehouses and 16 suppliers. Of the 12,000 customer records, 11,845 have a fulfilled purchase in the complete observation window. There are 90,334 distinct orders with at least one fulfilled line.

Demand varies with weekends, a rising baseline, winter category seasonality, a fictional October/November festive promotion, category/region preferences, uneven size/colour preference and launch dates. The festival window is a generic simulation assumption, not an official holiday calendar or a claim about Bene Kleed campaigns.

Supplier POs are reviewed weekly, with lead times and MOQ quantities. Receipts arrive before the day's sales, followed by real return events. Orders are fulfilled only if inventory is available. Selected T-shirt and oversized styles have longer supply delays late in the period. Certain styles receive deliberately high opening stock and weak demand, creating measurable ageing and dead stock. Channel costs, return propensities, discount depth and late-period marketplace growth are linked, so revenue and contribution can diverge.

Returned resalable units re-enter the FIFO queue with their original receipt date. Partial returns are permitted; non-resalable returns create no stock recovery. The same source receipt may be allocated into multiple sale/return movements; quantities, not receipt-row counts, determine balances.

Raw `fact_sales.csv` contains 40 duplicates and 24 examples each of invalid dates, alternate date format, missing customer IDs, invalid product IDs, negative prices, zero quantities, discounts over 100%, missing warehouses and incorrect gross sales. Raw returns contain 12 impossible over-returns. These yield **268 logged exceptions**. Separate trusted operational ledgers allow audited field recovery. A production pipeline without that trusted source should quarantine unresolved rows; this project never fills unknown keys using invented customer or SKU data.

Directories remain separate:

- `data/raw`: dirty source exports and immutable operational reconciliation ledgers.
- `data/processed`: cleaned facts, dimensions and calculated analyses.
- `data/sample`: small reproducible slices for quick inspection.
- `frontend/public/data`: compact integer tuple exports used by the static application.
- `reports/powerbi/data`: full typed CSV input tables for Power BI.

Raw CSVs and a manifest make the same seeded build reproducible. Run `python -m pipelines.build` to regenerate all data; `--reuse-raw` reruns cleaning and analysis without regenerating sources. The SQLite file is built in a temporary file and atomically replaced. PostgreSQL loading is a transaction, so repeated full refreshes do not append duplicates. Incremental CDC is intentionally not claimed.

Simulation pattern strengths are not population estimates. The project demonstrates analytical and engineering methods, not a forecast of a real retailer's performance.
