# RetailIQ interview guide

This guide describes the implemented project. Do not claim real customer adoption, real-world revenue improvements, a deployed Python backend, native Excel pivots or a tested PBIX. The dataset is synthetic. The candidate context in the supplied brief is final-year B.Tech, IIITDM Jabalpur, graduating in 2027.

## Explain This Project in Simple English

“I built RetailIQ to help a fashion retailer decide what to sell, what to replenish and where profit is leaking. I created a reproducible fictional retail dataset, cleaned controlled errors and checked that sales, returns and inventory reconcile. The platform connects an interactive dashboard with SQL analyses, Excel reporting and Power BI-ready assets. Its strongest part is inventory: I calculate age from actual receipt layers, compare stock cover with supplier lead time and show the assumptions behind each reorder suggestion. The project demonstrates methods; it does not claim that a real company achieved the simulated results.”

## Trace one order before studying the dashboards

Open `data/processed/fact_sales.csv`, locate a fulfilled `line_id`, then find that ID in `fact_returns.csv` and in stock movements. Read `pipelines/etl.py`: returns are grouped by line_id once, and then each financial amount is calculated on one sales line. Read `analytics/metrics.py` for the same definitions used in reports and API. Open the product in the web dashboard and compare the filtered totals.

A hypothetical example for explanation: two units at INR 1,000 each, INR 200 total discount, one unit returned for INR 900, unit cost INR 400. Gross = INR 2,000; net sales = INR 1,800; net revenue = INR 900. If the returned unit is resalable, net COGS = INR 400 and GP = INR 500. If it is not resalable, net COGS = INR 800 and GP = INR 100. Fees, shipping and return processing then reduce contribution. This is a teaching fixture, not a row asserted to exist in the dataset.

## Formulas with units

- Revenue (INR) = gross sales (INR) − discounts (INR) − refunds (INR).
- Gross margin (dimensionless, displayed %) = gross profit (INR) / net revenue (INR).
- Daily demand μ (units/day) = shipped units during 90 calendar days / 90 days.
- Safety stock SS (units) = ceil(z × σ × √(L + R)), where z=1.65 is dimensionless, σ is standard deviation of daily units, L is supplier lead time in days and R=7 days is the review cycle. Independence/fixed-lead assumptions make this an approximation.
- Reorder point ROP (units) = ceil(μ × L + SS).
- Inventory position (units) = on hand − reserved + on order.
- Suggested order Q (units) = MOQ × ceil(max(0, μ × (L + R) + SS − inventory position) / MOQ), where MOQ is units per minimum order increment.
- Days cover (days) = on hand (units) / μ (units/day). Weeks cover = days cover / 7 days/week.
- WAPE = Σ|actual − forecast| / Σ actual, using test-period unit demand. Undefined if total actual demand is zero.

## Interview questions and practical answers

1. **Why did you build RetailIQ?** Fashion retail decisions connect demand, stock and margin. I wanted to show a business decision with traceable evidence, rather than only a sales chart.

2. **Is this a Bene Kleed project?** No. It is an independent portfolio project for a fictional retailer. I used the competency list in my brief, not confidential Bene Kleed data.

3. **What data did you use?** A deterministic NumPy simulation with seed 42727: 155,069 order lines, 12,000 customer dimension records, 1,280 SKUs and 24 months. Some customer records and SKUs have no fulfilled purchases; a dimension count is not an active-buyer count.

4. **Why synthetic data?** It lets me model linked demand, stock, returns and costs reproducibly and expose the accounting assumptions. The limitation is that simulated relationships do not prove a real market effect.

5. **How is demand realistic?** It varies with weekends, generic festive campaigns, winter categories, regions, sizes, colours and launch dates. Stocks constrain actual fulfilment and supplier receipts arrive with delays.

6. **What is the table grain?** The grain states what one row means. fact_sales is one attempted order line, inventory snapshots are SKU/warehouse/date, and targets are month/channel/category/warehouse.

7. **Fact versus dimension?** Facts hold measurable events or balances. Dimensions describe products, customers, dates, channels, suppliers, promotions and warehouses.

8. **Why PostgreSQL?** It supports typed data, constraints, transactional loading, window functions and business-oriented SQL. I also provide a low-memory SQLite demo and test SQL with embedded PostgreSQL through PGlite.

9. **Did you test a networked PostgreSQL server?** No. The PostgreSQL DDL, constraints, COPY loads and 32 analyses were executed in PGlite's real PostgreSQL engine compiled to WebAssembly. The Docker/networked-server setup remains a local verification step.

10. **Why a star schema?** Dimension filters can reach each fact without multiplying measures. It makes the meaning of SKU, date and channel consistent across analyses.

11. **Why not join all facts together?** Two return events or many inventory snapshots can multiply a sales row. I aggregate returns once to line_id and compare independently aggregated facts at compatible grains.

12. **What does the ETL do?** It preserves raw files, detects source issues, repairs against a trusted operational ledger, calculates financial fields, validates controls, saves cleaned CSVs and atomically replaces the demo database.

13. **Why use a separate trusted ledger?** It provides an auditable source for the deliberately corrupted fields. In production, without an authoritative source I would quarantine unresolved records instead of inventing values.

14. **What errors did you inject?** Duplicates, inconsistent/invalid dates, missing IDs, an orphan product, negative price, invalid quantity, invalid discount, missing warehouse, gross-sales discrepancy and impossible returns. The exception report contains 268 issues.

15. **How do repeated loads avoid duplicates?** The demo rebuilds a replacement file atomically. PostgreSQL performs a full refresh inside one transaction. I do not claim incremental CDC.

16. **Why store money as paise?** Integer arithmetic avoids binary floating-point drift in financial reconciliations. I convert to INR only for presentation and the main Excel workbook.

17. **Gross sales versus net revenue?** Gross is list-price value of fulfilled units. Net revenue deducts discounts and observed refunds. Cancelled and stockout attempts do not generate revenue.

18. **Gross profit versus contribution?** GP deducts net COGS from revenue. Contribution additionally deducts fees, allocated line-level outbound shipping and return handling. Fixed overhead and tax are outside scope.

19. **How are damaged returns handled?** They generate a refund and handling cost but no inventory recovery. Their COGS remains expensed. Only resalable units recover inventory cost.

20. **Do you deduct discounts twice?** No. Net sales already excludes discounts. The bridge is gross − discount − refund = revenue, then revenue − costs = profit/contribution.

21. **How do you count orders?** DISTINCT order_id among fulfilled lines in the selected context. I do not sum category-level distinct-order counts, because one order can contain multiple categories.

22. **What is AOV here?** Return-adjusted net revenue divided by distinct fulfilled orders. I label it clearly because checkout AOV before returns would be a different metric.

23. **What is the return rate?** Returned units divided by shipped units. A partial return counts actual returned units, not the whole line or whole order.

24. **Can recent return rates mislead?** Yes. Returns occur up to 25 days after shipment, while the extract stops on 30 Nov. I include a mature-cohort SQL comparison that excludes orders after 5 Nov.

25. **How do targets handle a partial month?** The monthly plan is allocated evenly over calendar days. A 15-day slice of a 30-day month gets half the monthly plan. This is an explicit planning assumption.

26. **What do LAG and LEAD solve?** LAG compares revenue with a previous month or year. LEAD measures the next observed receipt date to inspect supply gaps.

27. **ROW_NUMBER versus RANK versus DENSE_RANK?** ROW_NUMBER assigns one unique position, useful for one dominant order line. RANK leaves gaps after ties. DENSE_RANK keeps tied ranks without gaps.

28. **How does ABC analysis work?** Rank SKUs by net revenue and calculate cumulative contribution. SKUs forming the first 80% are A, the next 15% B and the rest C. The threshold-crossing SKU stays in the preceding group.

29. **How do you calculate ageing correctly?** I consume oldest receipt layers first. Remaining units keep their original receipt dates, and age is cutoff minus receipt date. Product launch date does not substitute for stock age.

30. **What happens to the age of resalable returns?** I preserve the original receipt date when units re-enter stock. Treating the return date as a fresh receipt would hide old inventory.

31. **How do stock movements reconcile?** Opening units + supplier receipts + resalable return-ins − shipped units equals closing stock for every SKU/warehouse. Every position is checked, not just the grand total.

32. **Dead stock versus old stock?** Dead stock is >180 days old with no shipped demand in the last 90 days for that SKU/warehouse. Old stock that still sells is not automatically dead stock.

33. **What is working capital locked in inventory?** Remaining units multiplied by unit cost. It describes cost exposure, not how much cash a clearance will recover.

34. **How is safety stock calculated?** The implementation uses 1.65 × daily demand standard deviation × √(lead time + review period). It includes zero-sales days and assumes independent demand and fixed lead time.

35. **Reorder point versus suggested quantity?** ROP covers lead-time demand plus safety stock. The suggested periodic-review order targets lead time plus the next 7-day review interval, subtracts inventory position and rounds to MOQ.

36. **Why include on-order stock?** An existing PO is already committed supply. Ignoring it can over-order, although its receipt date still needs review before resolving an immediate stockout risk.

37. **How do you handle no demand?** Cover is unavailable, shown as No demand. I do not divide by zero or label zero sales as healthy demand. Old no-demand stock enters the dead-stock review.

38. **What is sell-through?** My SQL definition is gross shipped units divided by opening stock + receipts + resalable returns over the full period. I state the denominator because retail definitions differ.

39. **What is GMROI?** Period GP divided by mean sampled inventory cost. I use opening/month-end samples and state that this is not a daily time-weighted average or an annualised ratio.

40. **Why ignore channel filters on stock?** Stock is shared by all channels. Applying channel-only demand to a physical total stock balance could suggest excessive cover or incorrect replenishment.

41. **What are RFM segments?** Recency measures days since purchase, frequency counts distinct orders, monetary value sums historical revenue. Quintile scores support analysis, while transparent thresholds determine the displayed action segment.

42. **Is customer value a prediction?** No. It is historical observed net revenue in the selected window. I do not call it predictive customer lifetime value.

43. **What does cohort retention show?** Among customers first purchasing in a month, what fraction buys again in each observed later month. Future months remain unavailable, not zero.

44. **Why can SQL RFM scores differ from Python?** SQL NTILE can split tied values using customer ID. Python and TypeScript use average percentile ranks. The guide documents this difference so tied scores are not falsely called identical.

45. **Which Excel skills can you demonstrate?** SUMIFS, COUNTIFS, XLOOKUP, INDEX/MATCH, IF, IFERROR, EDATE, structured references, validation, conditional formats and editable charts. I can trace each example to a source table.

46. **Does your workbook already contain native pivots?** No. It contains source tables, formulas and regular charts. I provide exact native PivotTable/PivotChart instructions and would demonstrate the genuine feature in Excel.

47. **What does Power Query do?** The M function imports UTF-8 CSVs and applies explicit date and numeric types. A separate query expands monthly targets into daily amounts for correct date slicing.

48. **What is DAX filter context?** The current slicers, rows and visual interactions determine which fact rows a measure evaluates. CALCULATE modifies that context; DIVIDE safely handles a missing/zero denominator.

49. **Why mark a date table?** Classic time-intelligence measures need a contiguous, unique date column and the correct relationship. The model guide marks dim_date and distinguishes order date from refund-event date.

50. **Why is inventory semi-additive?** Inventory can add across SKUs or warehouses at one time, but adding month-end stock across dates would not describe current inventory. Measures select the latest available snapshot.

51. **What forecasting methods did you compare?** A last-week seasonal naive baseline and ridge regression using known calendar features. Individual SKU forecasting is avoided where demand is too sparse.

52. **How did you prevent leakage?** I choose the method on a 28-day validation window before the untouched final 56-day test. No test outcomes enter model choice. Future forecasts then refit the chosen method on history available at cutoff.

53. **Why MAE and WAPE?** MAE gives average absolute error in units/day. WAPE gives total absolute error relative to total demand and handles zero-demand days better than daily percentage errors. WAPE is unavailable if all actuals are zero.

54. **Do forecasts automatically determine orders?** No. Reorder quantities use observable 90-day SKU demand and supply position. Category forecasts provide an additional planning check; they do not guarantee stock or sales.

55. **How are recommendations generated?** Deterministic rules flag stock cover below lead time, aged overstock, high unit returns with a minimum volume and low channel contribution. Each action exposes evidence, assumptions and source identifiers.

56. **Can you quantify business impact?** I can quantify observed synthetic exposure and explicitly model a scenario under stated assumptions. I cannot claim recommendations already improved a real company's profit or saved cash.

57. **Scenario: sales rise but margin falls. What would you check?** Split the change by channel mix, discount rate, return rate, unit cost and fulfilment costs. Reconcile the bridge first; then label causal explanations as hypotheses unless tested.

58. **Scenario: a popular size is out of stock but the style has excess stock. What next?** Inspect size-level stock and warehouse demand. Review inbound POs and transfer candidates. Do not treat total style inventory as proof that the required size is available.

59. **Scenario: finance and operations report different revenue. How do you respond?** Compare date basis, order status, tax treatment, discounts, refunds, partial returns and grain. Reconcile at a stable line identifier before changing dashboard logic.

60. **Scenario: the data includes an unknown SKU. Would you fill it?** Not with an invented SKU. I would preserve the raw row, log the exception, investigate the authoritative source and quarantine it if unresolved.

61. **What is actually deployed?** A static React/TypeScript dashboard calculating from the generated ledger. The Python/FastAPI service is included and locally tested; a separately hosted backend is not claimed.

62. **What tests are meaningful here?** Integer revenue/cost bridges, partial damaged returns, per-position stock movement and FIFO reconciliation, demand-zero handling, chronological forecasting, combined API filters, SQL constraints, frontend agreement and XLSX exports.

63. **How does this fit a 3 GB WSL machine?** Use the static demo or SQLite backend, avoid a running PostgreSQL container unless needed and build one process at a time. Do not run BI Desktop, Node builds and database verification concurrently on limited memory.

64. **What would you improve with real retailer access?** Validate stock reservation, actual supplier variability, tax and settlement data, per-order logistics allocation, real demand censoring, campaign experiments and actual user workflow requirements.

## Two honest trade-offs to volunteer

The Python business pipeline and CSV reporting are reproducible using public dependencies. The tested XLSX authoring builder uses an installed artifact runtime that is not a public npm package, so fresh XLSX generation on an ordinary WSL installation needs manual setup or a different writer. Included Excel files open normally. Native Power BI Desktop and Excel PivotTable execution remain manual verification steps. Those limits are documented instead of hidden.

The web demo recalculates filters from a compact extract and does not pretend to be a live transactional production system. That keeps the demonstration affordable, responsive and understandable while preserving the full backend/database source for technical review.

## Five-day learning and practice plan

| Day | Read and do | Evidence you should produce yourself |
|---|---|---|
| 1: business/accounting | Read BUSINESS_DEFINITIONS.md and follow one partial return through raw ledger, ETL and fact_sales | Explain gross → contribution with units and no double deductions |
| 2: SQL/model | Open schema and run queries 01, 04, 07, 15, 17 and 24 | Draw grains/relationships and explain why fact joins can multiply values |
| 3: inventory | Read FIFO, stock movement and inventory functions; open one critical and one aged SKU | Calculate safety stock, inventory position and MOQ order by hand |
| 4: Excel/Power BI | Change the Formula Guide selector, trace SUMIFS, create a real pivot in Excel and assemble the first Power BI page | Reconcile revenue and stock against Python controls; state manual setup honestly |
| 5: forecasting/demo | Read forecast.py, run tests, practise the demo and scenario questions | Explain the split, MAE/WAPE, one risk and one improvement without notes |

Practise by changing one real filter or input and predicting the direction of the result before looking. Explain uncertainty in ordinary words. Use the three recruiter scripts only after you can trace the calculations independently.
