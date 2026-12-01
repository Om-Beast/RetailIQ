# Report pages, filters and drill-through

Each page answers a specific management question. Definitions match `docs/BUSINESS_DEFINITIONS.md`.

| Page | Decision | Visuals | Interaction |
|---|---|---|---|
| Executive | What needs management attention? | Net revenue, GP, contribution, AOV, returns, target cards; monthly revenue/target; channel margin table; category bars | Date, channel, category, warehouse; previous-year and previous-month cards |
| Sales | Which channel/category drives variance? | Daily/monthly trend, target/actual variance table, customer-region bars | Hierarchy channel > category > product > SKU; drill-through product_id |
| Product | Which sizes/colours deserve attention? | SKU revenue/CM/returns, ABC rank, size/colour bars, Pareto cumulative revenue | Search SKU; threshold return rate >24%, minimum 100 shipped units |
| Inventory | Where should supply move or replenish? | Latest stock, value, ageing cost, reorder plan, cover/lead table, supplier delays | Category/warehouse slicers; disable channel slicer; show snapshot date |
| Customer | Which segments need retention action? | RFM segment revenue, buyer count, repeat rate, monthly retention matrix | Historical values, not predictive CLV; cohort maturity clearly labelled |
| Profitability | Where does gross sales leak? | Gross-to-contribution waterfall, fees/returns by channel, discount-band CM | Drill-through product or channel; show fee/return assumptions |
| Forecast | What is a reasonable planning estimate? | Selected-model vs naive backtest, test MAE/WAPE, 30-day forecast | Category only, fixed cutoff; validation-based model choice |
| Quality | Can the business trust the totals? | Imported exceptions, repaired rule counts, financial and stock controls | Full ETL scope; source row trace |

Drill-through setup: add `dim_product[product_id]` to the product detail page's Drill-through field well; enable Keep all filters and add Back. SKU detail shows sizes/colours and warehouse stock. Add `dim_channel[channel_id]` to a separate channel drill-through page. Use synced slicers only for compatible grains. Inventory and forecast pages must not imply that channel filters reduce shared stock or refit fixed models.

Waterfall categories come from a disconnected ordered table: Gross Sales, Discounts, Refunds, Net COGS, Channel Fees, Shipping, Return Processing, Contribution. A SWITCH measure returns the starting/ending totals or negative cost values. Mark Gross Sales and Contribution as totals. Use [Net Revenue] as an optional intermediate total; never deduct refunds twice.

Conditional formats: red for negative contribution or stock cover below supplier lead time, amber for stock cost >90 days old, emerald for positive target achievement. Labels and scales must remain readable at 100% zoom. Add tooltips stating metric definitions and the return maturity cutoff.
