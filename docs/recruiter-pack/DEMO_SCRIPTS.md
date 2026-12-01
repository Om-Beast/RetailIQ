# Recruiter explanation scripts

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
