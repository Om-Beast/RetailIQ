# Requirements and job competency mapping

The attachment supplied for this build was a project specification. The original Bene Kleed job-description document and candidate resume were not attached. This mapping therefore uses the competencies explicitly enumerated in that specification. Graduation year **2027** and GitHub identity **Om-Beast** come from the supplied project brief.

| Competency | Implemented evidence | How to demonstrate |
|---|---|---|
| Business analysis | Business definitions, calculated case study, five recommendation rules | Explain a management decision before opening a chart |
| SQL / PostgreSQL | 32 executable analyses, typed DDL, constraints, transactional loading | Run `npm run test:postgres` and inspect saved query outputs |
| Excel | Fourteen-sheet workbook with live formulas, source tables and charts | Change the Formula Guide channel selector; inspect the underlying SUMIFS |
| PivotTables / PivotCharts | Source tables plus precise native Excel assembly guide | Build a real pivot in Excel; do not claim supplied native pivots |
| XLOOKUP, INDEX/MATCH | SKU category lookup and live equivalent example | Trace category back to Product Source |
| SUMIFS / COUNTIFS | Channel sales build, target build, Formula Guide | Change a bounded input and inspect the dependent totals |
| Power Query | Typed CSV M function and daily target-allocation query | Import in Desktop and explain type and grain decisions |
| Power BI / DAX | Source tables, 40+ measure definitions, theme, relationships and page specs | Assemble in Desktop, reconcile controls, then save a genuine PBIX |
| KPI monitoring | Web/API/Excel gross-to-net, contribution, AOV and return rate | Explain numerator, denominator and cutoff |
| MIS reporting | Eight CSV and Excel reports, metadata, automated pipeline | Re-run CSV outputs and inspect the measured authoring runtime |
| Sales / revenue | Trends, channel/category/region analyses, distinct orders | Show why category order counts cannot be added |
| Product / SKU analysis | ABC/Pareto, margins, sizes, colours, returns, searchable table | Drill from category to SKU and warehouse position |
| Inventory ageing | FIFO movement allocations and remaining original receipt layers | Reconcile age bucket units to on-hand units |
| Stock movement | Opening, PO receipts, shipments and return-in events | Run the per-position movement reconciliation query |
| Replenishment | Safety stock, reorder point, MOQ and outstanding POs | Open an inventory detail and calculate the quantity independently |
| Demand / supply | Category seasonality, supplier delays, stockout attempts, forecasts | Explain that fulfilled demand is censored by availability |
| Data cleaning | 268 logged controlled exceptions | Inspect raw records, rule and trusted-ledger repair |
| Reconciliation | 15 pipeline controls plus PostgreSQL/frontend/workbook comparisons | Show exact integer paise and unit variances |
| Variance analysis | Monthly category/channel/warehouse plans and actuals | Inspect negative variance and check availability |
| Root-cause analysis | Channel mix, discount, returns and cost decomposition | Distinguish calculated associations from causal hypotheses |
| Reporting automation | Rebuild commands, atomic reloads, CI, measured runtime | Re-run deterministic inputs; do not fabricate manual time savings |
| Process improvement | One repeatable CSV workflow replacing documented manual steps | Describe controls, refresh ownership and current limits |
| Customer analytics | RFM, repeat purchase, cohorts, category affinity | Show mature cohorts and historical, not predictive, value |
| Recommendations | Problem, metric, affected entity, priority, action and assumptions | Open an action and inspect its source trace |

Manual native BI assembly and optional report-authoring runtime setup are explicit limits, not unimplemented claims disguised as completed features. No project outcome states that a real retailer improved sales, saved cash or adopted the platform.
