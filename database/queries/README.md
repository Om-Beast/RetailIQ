# Executed business SQL portfolio

All 32 SQL files ran successfully against the supplied data in embedded PostgreSQL (PGlite). Monetary columns are paise. Full reproducible outputs are in `database/outputs`. This is synthetic retail analysis, not a real brand report.

## 01. How much gross sales becomes contribution?
SQL solution: [01_executive_reconciliation.sql](01_executive_reconciliation.sql). Full output: [JSON](../outputs/executive_reconciliation.json). Returned 1 rows.

Actual output sample:
```json
[
  {
    "gross_paise": "26281208300",
    "discount_paise": "5349311963",
    "refunds_paise": "2809366323",
    "revenue_paise": "18122530014",
    "cogs_paise": "9368279300",
    "gross_profit_paise": "8754250714",
    "contribution_paise": "5299908149",
    "orders": 90334
  }
]
```

Interpretation: Read the bridge in paise. Orders are distinct fulfilled orders; an attempted order is not revenue.

Recommended action: Review the largest cost deductions before expanding discounts.

## 02. Which months grew or declined?
SQL solution: [02_monthly_mom.sql](02_monthly_mom.sql). Full output: [JSON](../outputs/monthly_mom.json). Returned 24 rows.

Actual output sample:
```json
[
  {
    "month": "2024-12-01T00:00:00.000Z",
    "revenue_paise": "695659642",
    "previous_paise": null,
    "mom": null
  },
  {
    "month": "2025-01-01T00:00:00.000Z",
    "revenue_paise": "685829986",
    "previous_paise": "695659642",
    "mom": "-0.01412997880937873927"
  },
  {
    "month": "2025-02-01T00:00:00.000Z",
    "revenue_paise": "634226647",
    "previous_paise": "685829986",
    "mom": "-0.07524217379436658227"
  }
]
```

Interpretation: The first month has no previous observation. Growth is a ratio of aggregate currency amounts.

Recommended action: Investigate channel mix and promotion intensity in declining months.

## 03. How does monthly revenue compare with the same month last year?
SQL solution: [03_monthly_yoy.sql](03_monthly_yoy.sql). Full output: [JSON](../outputs/monthly_yoy.json). Returned 24 rows.

Actual output sample:
```json
[
  {
    "month": "2024-12-01T00:00:00.000Z",
    "revenue_paise": "695659642",
    "yoy": null
  },
  {
    "month": "2025-01-01T00:00:00.000Z",
    "revenue_paise": "685829986",
    "yoy": null
  },
  {
    "month": "2025-02-01T00:00:00.000Z",
    "revenue_paise": "634226647",
    "yoy": null
  }
]
```

Interpretation: The simulation includes every month. The first 12 observations have no prior-year baseline.

Recommended action: Use annual seasonality before attributing a change to a campaign.

## 04. Does the highest-revenue channel also have the highest margin?
SQL solution: [04_channel_profitability.sql](04_channel_profitability.sql). Full output: [JSON](../outputs/channel_profitability.json). Returned 4 rows.

Actual output sample:
```json
[
  {
    "channel": "DTC Website",
    "revenue_paise": "7145852578",
    "contribution_paise": "3288780325",
    "contribution_margin": "0.46023624040680566080",
    "unit_return_rate": "0.09562708565072302558"
  },
  {
    "channel": "Fashion Marketplace",
    "revenue_paise": "5403292955",
    "contribution_paise": "2500895",
    "contribution_margin": "0.00046284645693433441",
    "unit_return_rate": "0.21105809261512841863"
  },
  {
    "channel": "Retail Stores",
    "revenue_paise": "4250210652",
    "contribution_paise": "2137966028",
    "contribution_margin": "0.50302589755026570387",
    "unit_return_rate": "0.06539382443483939177"
  }
]
```

Interpretation: Contribution includes fees, shipping and return processing. Fixed overhead is excluded.

Recommended action: Use contribution and service quality when allocating incremental channel spend.

## 05. Which categories contribute the most revenue?
SQL solution: [05_category_ranking.sql](05_category_ranking.sql). Full output: [JSON](../outputs/category_ranking.json). Returned 8 rows.

Actual output sample:
```json
[
  {
    "category": "Jackets",
    "revenue_paise": "3657530299",
    "profit_paise": "1773146899",
    "revenue_rank": 1
  },
  {
    "category": "Cargo Pants",
    "revenue_paise": "2532844249",
    "profit_paise": "1218547849",
    "revenue_rank": 2
  },
  {
    "category": "Hoodies",
    "revenue_paise": "2460977737",
    "profit_paise": "1193101937",
    "revenue_rank": 3
  }
]
```

Interpretation: Ranking is based on the same returned-order revenue definition used in the dashboard.

Recommended action: Prioritise commercially significant categories for range reviews.

## 06. Which SKUs produce the highest gross profit?
SQL solution: [06_sku_margin_rank.sql](06_sku_margin_rank.sql). Full output: [JSON](../outputs/sku_margin_rank.json). Returned 50 rows.

Actual output sample:
```json
[
  {
    "sku": "RQ-0601-M-BL",
    "category": "Jackets",
    "profit_paise": "30109362",
    "category_rank": 1
  },
  {
    "sku": "RQ-0605-L-BL",
    "category": "Jackets",
    "profit_paise": "30000380",
    "category_rank": 2
  },
  {
    "sku": "RQ-0603-M-BL",
    "category": "Jackets",
    "profit_paise": "29841092",
    "category_rank": 3
  }
]
```

Interpretation: Dense rank preserves ties within each category. These are SKU, not style, results.

Recommended action: Check availability on the strongest profit-generating sizes and colours.

## 07. Which SKUs account for the first 80% of revenue?
SQL solution: [07_abc_pareto.sql](07_abc_pareto.sql). Full output: [JSON](../outputs/abc_pareto.json). Returned 1,277 rows.

Actual output sample:
```json
[
  {
    "sku": "RQ-0601-M-BL",
    "product_id": 809,
    "revenue_paise": "70590462",
    "share_before": "0.0000000000000000000000000000",
    "abc": "A"
  },
  {
    "sku": "RQ-0605-L-BL",
    "product_id": 893,
    "revenue_paise": "70441980",
    "share_before": "0.00389517699490454821",
    "abc": "A"
  },
  {
    "sku": "RQ-0602-M-BL",
    "product_id": 829,
    "revenue_paise": "61086715",
    "share_before": "0.00778216076293154153",
    "abc": "A"
  }
]
```

Interpretation: The SKU crossing a threshold stays in the preceding class. Ties use product ID for deterministic results.

Recommended action: Protect availability of A items while reviewing the economics of C inventory.

## 08. Which customers have the strongest recent purchase history?
SQL solution: [08_customer_rfm.sql](08_customer_rfm.sql). Full output: [JSON](../outputs/customer_rfm.json). Returned 11,845 rows.

Actual output sample:
```json
[
  {
    "customer_id": 11803,
    "recency_days": 0,
    "frequency": 241,
    "monetary_paise": "51223155",
    "r_score": 5,
    "f_score": 5,
    "m_score": 5
  },
  {
    "customer_id": 400,
    "recency_days": 1,
    "frequency": 258,
    "monetary_paise": "50693331",
    "r_score": 5,
    "f_score": 5,
    "m_score": 5
  },
  {
    "customer_id": 11569,
    "recency_days": 0,
    "frequency": 211,
    "monetary_paise": "40793062",
    "r_score": 5,
    "f_score": 5,
    "m_score": 5
  }
]
```

Interpretation: SQL NTILE uses customer-ID tie breaks; Python uses average-rank quintiles. Exact tied scores can differ, and neither score is predictive CLV.

Recommended action: Use segment-specific retention messages, not indiscriminate discounts.

## 09. What share of purchasing customers bought more than once?
SQL solution: [09_repeat_purchase.sql](09_repeat_purchase.sql). Full output: [JSON](../outputs/repeat_purchase.json). Returned 1 rows.

Actual output sample:
```json
[
  {
    "customers": 11845,
    "repeat_customers": 11260,
    "repeat_rate": "0.95061207260447446180"
  }
]
```

Interpretation: A multi-line order is counted once. The denominator contains actual buyers.

Recommended action: Track the second-purchase experience for new customers.

## 10. Do acquired customer cohorts continue purchasing?
SQL solution: [10_cohort_retention.sql](10_cohort_retention.sql). Full output: [JSON](../outputs/cohort_retention.json). Returned 300 rows.

Actual output sample:
```json
[
  {
    "cohort": "2024-12-01T00:00:00.000Z",
    "month": "2024-12-01T00:00:00.000Z",
    "cohort_size": 2273,
    "active_customers": 2273,
    "retention": "1.00000000000000000000"
  },
  {
    "cohort": "2024-12-01T00:00:00.000Z",
    "month": "2025-01-01T00:00:00.000Z",
    "cohort_size": 2273,
    "active_customers": 649,
    "retention": "0.28552573691157061153"
  },
  {
    "cohort": "2024-12-01T00:00:00.000Z",
    "month": "2025-02-01T00:00:00.000Z",
    "cohort_size": 2273,
    "active_customers": 605,
    "retention": "0.26616805983282006159"
  }
]
```

Interpretation: Only observed periods appear. Future months are unavailable, not zero retention.

Recommended action: Compare cohorts at equal maturity before judging retention.

## 11. Where is the current inventory capital held?
SQL solution: [11_latest_inventory.sql](11_latest_inventory.sql). Full output: [JSON](../outputs/latest_inventory.json). Returned 3 rows.

Actual output sample:
```json
[
  {
    "warehouse": "Mumbai FC",
    "units": "13843",
    "value_paise": "977551300"
  },
  {
    "warehouse": "Bengaluru FC",
    "units": "13631",
    "value_paise": "968481600"
  },
  {
    "warehouse": "Delhi FC",
    "units": "13162",
    "value_paise": "914037700"
  }
]
```

Interpretation: Inventory is a point-in-time balance. Never sum month-end balances into a stock quantity.

Recommended action: Review capital allocation between warehouses before placing new orders.

## 12. How old are the units still held at the cutoff?
SQL solution: [12_fifo_ageing.sql](12_fifo_ageing.sql). Full output: [JSON](../outputs/fifo_ageing.json). Returned 5 rows.

Actual output sample:
```json
[
  {
    "age_bucket": "0-30",
    "units": "9359",
    "value_paise": "595277700"
  },
  {
    "age_bucket": "31-60",
    "units": "5286",
    "value_paise": "299651300"
  },
  {
    "age_bucket": "61-90",
    "units": "3063",
    "value_paise": "171657400"
  }
]
```

Interpretation: Age comes from remaining receipt layers. Resalable returns preserve original receipt dates.

Recommended action: Review older layers for transfers and controlled clearance.

## 13. Which old stock has no recent fulfilled demand?
SQL solution: [13_dead_stock.sql](13_dead_stock.sql). Full output: [JSON](../outputs/dead_stock.json). Returned 229 rows.

Actual output sample:
```json
[
  {
    "sku": "RQ-0608-S-BL",
    "warehouse_id": 2,
    "dead_units": "64",
    "cost_exposed_paise": "9401600"
  },
  {
    "sku": "RQ-0608-S-NA",
    "warehouse_id": 3,
    "dead_units": "63",
    "cost_exposed_paise": "9135000"
  },
  {
    "sku": "RQ-0608-XS-OL",
    "warehouse_id": 2,
    "dead_units": "62",
    "cost_exposed_paise": "9014800"
  }
]
```

Interpretation: The LEFT JOIN retains SKUs with no demand records. Cost exposure is not a promised cash recovery.

Recommended action: Pause procurement and review clearances for these positions.

## 14. Which stock positions should enter a replenishment review?
SQL solution: [14_reorder_plan.sql](14_reorder_plan.sql). Full output: [JSON](../outputs/reorder_plan.json). Returned 3,840 rows.

Actual output sample:
```json
[
  {
    "sku": "RQ-0205-M-NA",
    "warehouse_id": 2,
    "on_hand_qty": 6,
    "on_order_qty": 0,
    "lead_time_days": 13,
    "moq": 12,
    "mean_demand": "0.24444444444444444444",
    "safety": 5,
    "reorder_qty": 12
  },
  {
    "sku": "RQ-0507-M-BL",
    "warehouse_id": 1,
    "on_hand_qty": 1,
    "on_order_qty": 12,
    "lead_time_days": 20,
    "moq": 12,
    "mean_demand": "0.30000000000000000000",
    "safety": 6,
    "reorder_qty": 12
  },
  {
    "sku": "RQ-0304-S-OL",
    "warehouse_id": 2,
    "on_hand_qty": 4,
    "on_order_qty": 0,
    "lead_time_days": 12,
    "moq": 12,
    "mean_demand": "0.07777777777777777778",
    "safety": 3,
    "reorder_qty": 12
  }
]
```

Interpretation: All 90 calendar days enter the denominator. Supply position includes outstanding purchase orders.

Recommended action: Review inbound receipt dates and lost sales before approving orders.

## 15. Do stock movements reconcile for every SKU and warehouse?
SQL solution: [15_inventory_reconciliation.sql](15_inventory_reconciliation.sql). Full output: [JSON](../outputs/inventory_reconciliation.json). Returned 3,840 rows.

Actual output sample:
```json
[
  {
    "product_id": 1,
    "warehouse_id": 1,
    "on_hand_qty": 13,
    "movement_balance": "13",
    "variance": "0"
  },
  {
    "product_id": 1,
    "warehouse_id": 2,
    "on_hand_qty": 13,
    "movement_balance": "13",
    "variance": "0"
  },
  {
    "product_id": 1,
    "warehouse_id": 3,
    "on_hand_qty": 3,
    "movement_balance": "3",
    "variance": "0"
  }
]
```

Interpretation: Every variance should be exactly zero units. Opening stock is an explicit movement.

Recommended action: Block publication if any position fails reconciliation.

## 16. Which return reasons account for the most units and refunds?
SQL solution: [16_return_reasons.sql](16_return_reasons.sql). Full output: [JSON](../outputs/return_reasons.json). Returned 4 rows.

Actual output sample:
```json
[
  {
    "reason": "Size / fit",
    "returned_units": "13128",
    "refund_paise": "1560663293"
  },
  {
    "reason": "Changed mind",
    "returned_units": "6086",
    "refund_paise": "725724678"
  },
  {
    "reason": "Quality issue",
    "returned_units": "3346",
    "refund_paise": "390657420"
  }
]
```

Interpretation: Reasons are categorical simulation outcomes. Refunds reflect actual partial-return quantities.

Recommended action: Inspect fit-related reasons alongside size-level demand and returns.

## 17. Do enriched sales refunds equal the independent return fact?
SQL solution: [17_return_fact_reconciliation.sql](17_return_fact_reconciliation.sql). Full output: [JSON](../outputs/return_fact_reconciliation.json). Returned 1 rows.

Actual output sample:
```json
[
  {
    "mismatched_lines": 0
  }
]
```

Interpretation: Return facts are aggregated to their sales-line grain before joining. Expected mismatches are zero.

Recommended action: Fail the reporting run on a return reconciliation mismatch.

## 18. How does contribution vary with discount depth?
SQL solution: [18_discount_profitability.sql](18_discount_profitability.sql). Full output: [JSON](../outputs/discount_profitability.json). Returned 4 rows.

Actual output sample:
```json
[
  {
    "discount_band": "<15%",
    "revenue_paise": "8806781243",
    "contribution_margin": "0.48886780450258993676",
    "fulfilled_lines": 60532
  },
  {
    "discount_band": "15-29%",
    "revenue_paise": "5652290672",
    "contribution_margin": "0.22493141998129709774",
    "fulfilled_lines": 47365
  },
  {
    "discount_band": "30-44%",
    "revenue_paise": "3519811699",
    "contribution_margin": "-0.06804229046344788571",
    "fulfilled_lines": 38680
  }
]
```

Interpretation: Band comparisons mix products and channels. They do not prove a causal discount effect.

Recommended action: Review deeply discounted, low-contribution ranges before the next campaign.

## 19. Which customer regions contribute the most?
SQL solution: [19_regional_sales.sql](19_regional_sales.sql). Full output: [JSON](../outputs/regional_sales.json). Returned 4 rows.

Actual output sample:
```json
[
  {
    "region": "North",
    "revenue_paise": "5242190286",
    "contribution_paise": "1555021680",
    "orders": 25203
  },
  {
    "region": "South",
    "revenue_paise": "5199678100",
    "contribution_paise": "1516396727",
    "orders": 26285
  },
  {
    "region": "West",
    "revenue_paise": "4843369494",
    "contribution_paise": "1406394802",
    "orders": 24518
  }
]
```

Interpretation: Region belongs to the customer; warehouse is a different operational dimension.

Recommended action: Compare local availability and category preferences before planning supply.

## 20. What is cumulative realised revenue through the period?
SQL solution: [20_running_revenue.sql](20_running_revenue.sql). Full output: [JSON](../outputs/running_revenue.json). Returned 730 rows.

Actual output sample:
```json
[
  {
    "order_date": "2024-12-01T00:00:00.000Z",
    "revenue_paise": "21496458",
    "running_revenue_paise": "21496458"
  },
  {
    "order_date": "2024-12-02T00:00:00.000Z",
    "revenue_paise": "21207710",
    "running_revenue_paise": "42704168"
  },
  {
    "order_date": "2024-12-03T00:00:00.000Z",
    "revenue_paise": "25724166",
    "running_revenue_paise": "68428334"
  }
]
```

Interpretation: Daily totals are aggregated before the running window is applied.

Recommended action: Compare pace against the seasonally appropriate sales plan.

## 21. Where are the largest gaps between receipts?
SQL solution: [21_receipt_gaps.sql](21_receipt_gaps.sql). Full output: [JSON](../outputs/receipt_gaps.json). Returned 50 rows.

Actual output sample:
```json
[
  {
    "sku": "RQ-0502-XL-OL",
    "product_id": 679,
    "warehouse_id": 1,
    "movement_date": "2025-01-28T00:00:00.000Z",
    "days_to_next_receipt": 670
  },
  {
    "sku": "RQ-0507-S-OL",
    "product_id": 767,
    "warehouse_id": 2,
    "movement_date": "2025-02-04T00:00:00.000Z",
    "days_to_next_receipt": 664
  },
  {
    "sku": "RQ-0601-S-OL",
    "product_id": 807,
    "warehouse_id": 2,
    "movement_date": "2025-01-21T00:00:00.000Z",
    "days_to_next_receipt": 660
  }
]
```

Interpretation: LEAD measures the next observed receipt, not an assumed supplier commitment.

Recommended action: Investigate receipt gaps on SKUs that also have stockout attempts.

## 22. Which suppliers frequently miss expected dates?
SQL solution: [22_supplier_leadtime.sql](22_supplier_leadtime.sql). Full output: [JSON](../outputs/supplier_leadtime.json). Returned 16 rows.

Actual output sample:
```json
[
  {
    "supplier": "Supplier 01",
    "received_pos": 898,
    "actual_lead_days": "18.4131403118040089",
    "average_delay_days": "2.4131403118040089",
    "late_share": "0.61915367483296213808"
  },
  {
    "supplier": "Supplier 13",
    "received_pos": 1078,
    "actual_lead_days": "12.1864564007421150",
    "average_delay_days": "2.1864564007421150",
    "late_share": "0.60296846011131725417"
  },
  {
    "supplier": "Supplier 03",
    "received_pos": 929,
    "actual_lead_days": "14.1087190527448870",
    "average_delay_days": "1.1087190527448870",
    "late_share": "0.58234660925726587729"
  }
]
```

Interpretation: Outstanding POs are excluded from realised lead-time averages.

Recommended action: Update supplier conversations and lead-time assumptions using observed delays.

## 23. Which line contributes the most revenue to each order?
SQL solution: [23_largest_line_per_order.sql](23_largest_line_per_order.sql). Full output: [JSON](../outputs/largest_line_per_order.json). Returned 50 rows.

Actual output sample:
```json
[
  {
    "order_id": 85106,
    "line_id": 143393,
    "product_id": 918,
    "net_revenue_paise": 925965,
    "position": 1
  },
  {
    "order_id": 33697,
    "line_id": 56781,
    "product_id": 951,
    "net_revenue_paise": 924324,
    "position": 1
  },
  {
    "order_id": 59622,
    "line_id": 100396,
    "product_id": 885,
    "net_revenue_paise": 911715,
    "position": 1
  }
]
```

Interpretation: ROW_NUMBER returns exactly one deterministic line per order.

Recommended action: Use the dominant basket item to inspect purchase and return behaviour.

## 24. Which month, channel and category combinations miss plan?
SQL solution: [24_target_variance.sql](24_target_variance.sql). Full output: [JSON](../outputs/target_variance.json). Returned 2,304 rows.

Actual output sample:
```json
[
  {
    "month_start": "2026-11-01T00:00:00.000Z",
    "channel": "DTC Website",
    "category": "T-shirts",
    "warehouse_id": 1,
    "target_revenue_paise": 27847742,
    "actual_paise": "9586000",
    "variance_paise": "-18261742",
    "achievement": "0.34422898632140444277"
  },
  {
    "month_start": "2025-11-01T00:00:00.000Z",
    "channel": "DTC Website",
    "category": "T-shirts",
    "warehouse_id": 1,
    "target_revenue_paise": 23270031,
    "actual_paise": "9158560",
    "variance_paise": "-14111471",
    "achievement": "0.39357747310263574638"
  },
  {
    "month_start": "2026-11-01T00:00:00.000Z",
    "channel": "Fashion Marketplace",
    "category": "T-shirts",
    "warehouse_id": 1,
    "target_revenue_paise": 24084533,
    "actual_paise": "10762654",
    "variance_paise": "-13321879",
    "achievement": "0.44686994761326698757"
  }
]
```

Interpretation: Facts are aggregated independently to the target grain before joining, avoiding multiplied targets.

Recommended action: Prioritise material negative variances and inspect availability versus demand.

## 25. Where could stock transfers reduce an imbalance?
SQL solution: [25_transfer_candidates.sql](25_transfer_candidates.sql). Full output: [JSON](../outputs/transfer_candidates.json). Returned 25 rows.

Actual output sample:
```json
[
  {
    "sku": "RQ-0101-L-OL",
    "source_warehouse": 3,
    "destination_warehouse": 2,
    "source_stock": 13,
    "destination_cover": "0.00000000000000000000",
    "suggested_units": "3"
  },
  {
    "sku": "RQ-0101-XL-BL",
    "source_warehouse": 1,
    "destination_warehouse": 2,
    "source_stock": 14,
    "destination_cover": "0.00000000000000000000",
    "suggested_units": "2"
  },
  {
    "sku": "RQ-0306-S-BL",
    "source_warehouse": 2,
    "destination_warehouse": 3,
    "source_stock": 16,
    "destination_cover": "0.00000000000000000000",
    "suggested_units": "3"
  }
]
```

Interpretation: Transfers are advisory candidates. The query does not model transport cost, service time or reserved commitments.

Recommended action: Validate transit time and inbound POs before authorising any transfer.

## 26. Which promotion rules coincide with weak contribution?
SQL solution: [26_promotion_review.sql](26_promotion_review.sql). Full output: [JSON](../outputs/promotion_review.json). Returned 4 rows.

Actual output sample:
```json
[
  {
    "promotion": "Marketplace growth campaign",
    "discounts_paise": "1624663760",
    "revenue_paise": "2162555458",
    "contribution_margin": "-0.08643527328213378933"
  },
  {
    "promotion": "Weekend event",
    "discounts_paise": "1047994560",
    "revenue_paise": "4046572602",
    "contribution_margin": "0.32786290263129696344"
  },
  {
    "promotion": "Festive campaign",
    "discounts_paise": "1125784591",
    "revenue_paise": "3253947473",
    "contribution_margin": "0.32925867854044489673"
  }
]
```

Interpretation: Campaign exposure is observational. Discounts and channel mix move together by design.

Recommended action: Consider a controlled test before making a broad causal claim.

## 27. What is each customer's highest-spend category?
SQL solution: [27_customer_affinity.sql](27_customer_affinity.sql). Full output: [JSON](../outputs/customer_affinity.json). Returned 100 rows.

Actual output sample:
```json
[
  {
    "customer_id": 11803,
    "category": "Jackets",
    "revenue_paise": "11526749"
  },
  {
    "customer_id": 70,
    "category": "Jackets",
    "revenue_paise": "8940842"
  },
  {
    "customer_id": 11569,
    "category": "Jeans",
    "revenue_paise": "8074574"
  }
]
```

Interpretation: Affinity is historical spending preference, not a prediction.

Recommended action: Use relevant category content while avoiding unsupported personalisation claims.

## 28. How much available stock was shipped during the full simulation?
SQL solution: [28_inventory_sellthrough.sql](28_inventory_sellthrough.sql). Full output: [JSON](../outputs/inventory_sellthrough.json). Returned 8 rows.

Actual output sample:
```json
[
  {
    "category": "Oversized Clothing",
    "shipped_units": "27964",
    "available_units": "31937",
    "gross_sellthrough": "0.87559883520681341391"
  },
  {
    "category": "T-shirts",
    "shipped_units": "24117",
    "available_units": "28146",
    "gross_sellthrough": "0.85685354934981880196"
  },
  {
    "category": "Shirts",
    "shipped_units": "24668",
    "available_units": "28884",
    "gross_sellthrough": "0.85403683700318515441"
  }
]
```

Interpretation: Gross unit sell-through = shipments / (opening + receipts + resalable returns). Returned units can re-enter supply; net sell-through would use retained units.

Recommended action: Compare like categories and time windows when reviewing stock productivity.

## 29. Which categories earn the most gross profit per inventory rupee?
SQL solution: [29_sampled_gmroi.sql](29_sampled_gmroi.sql). Full output: [JSON](../outputs/sampled_gmroi.json). Returned 8 rows.

Actual output sample:
```json
[
  {
    "category": "Oversized Clothing",
    "profit_paise": "1126376815",
    "cogs_paise": "1179598800",
    "average_sampled_inventory_paise": "187464144.00000000",
    "period_gmroi": "6.0084920292810768",
    "period_turnover": "6.2923969076454429"
  },
  {
    "category": "T-shirts",
    "profit_paise": "816585791",
    "cogs_paise": "839999000",
    "average_sampled_inventory_paise": "152830972.00000000",
    "period_gmroi": "5.3430648272000783",
    "period_turnover": "5.4962615823708823"
  },
  {
    "category": "Shirts",
    "profit_paise": "1068614879",
    "cogs_paise": "1165047300",
    "average_sampled_inventory_paise": "222595388.00000000",
    "period_gmroi": "4.8007053901763679",
    "period_turnover": "5.2339238043871780"
  }
]
```

Interpretation: The average uses sampled opening and month-end balances, not a daily time-weighted inventory mean. Ratios cover the full 730-day period.

Recommended action: Review low stock productivity alongside seasonality, availability and ageing.

## 30. Which SKUs lose the largest share of order attempts?
SQL solution: [30_stockout_attempts.sql](30_stockout_attempts.sql). Full output: [JSON](../outputs/stockout_attempts.json). Returned 50 rows.

Actual output sample:
```json
[
  {
    "sku": "RQ-0505-M-BL",
    "category": "Hoodies",
    "stockout_lines": 41,
    "attempted_lines": 295,
    "stockout_attempt_rate": "0.13898305084745762712"
  },
  {
    "sku": "RQ-0501-M-BL",
    "category": "Hoodies",
    "stockout_lines": 36,
    "attempted_lines": 277,
    "stockout_attempt_rate": "0.12996389891696750903"
  },
  {
    "sku": "RQ-0506-L-BL",
    "category": "Hoodies",
    "stockout_lines": 33,
    "attempted_lines": 274,
    "stockout_attempt_rate": "0.12043795620437956204"
  }
]
```

Interpretation: This rate measures attempted order lines in the simulator; it is not a demand-loss estimate for a real company.

Recommended action: Prioritise supply reviews for sustained demand with repeated availability failures.

## 31. How do return rates change when recent, immature orders are excluded?
SQL solution: [31_mature_returns.sql](31_mature_returns.sql). Full output: [JSON](../outputs/mature_returns.json). Returned 4 rows.

Actual output sample:
```json
[
  {
    "channel": "Fashion Marketplace",
    "mature_unit_return_rate": "0.21903930728819070110",
    "shipped_units": "58437"
  },
  {
    "channel": "Value Marketplace",
    "mature_unit_return_rate": "0.18393030009680542110",
    "shipped_units": "15495"
  },
  {
    "channel": "DTC Website",
    "mature_unit_return_rate": "0.09869731240750552683",
    "shipped_units": "54733"
  }
]
```

Interpretation: The simulator allows up to 25 days to return. Excluding newer orders reduces right-censoring.

Recommended action: Use a mature cohort to compare channel or product return rates.

## 32. Is channel mix associated with changes in contribution?
SQL solution: [32_monthly_mix_shift.sql](32_monthly_mix_shift.sql). Full output: [JSON](../outputs/monthly_mix_shift.json). Returned 96 rows.

Actual output sample:
```json
[
  {
    "month": "2024-12-01T00:00:00.000Z",
    "channel": "DTC Website",
    "revenue_paise": "280587429",
    "contribution_paise": "134531457",
    "revenue_share": "0.40334009918028276247",
    "contribution_margin": "0.47946359350261554305"
  },
  {
    "month": "2024-12-01T00:00:00.000Z",
    "channel": "Fashion Marketplace",
    "revenue_paise": "191754578",
    "contribution_paise": "11929157",
    "revenue_share": "0.27564424673064475400",
    "contribution_margin": "0.06221054602409544559"
  },
  {
    "month": "2024-12-01T00:00:00.000Z",
    "channel": "Retail Stores",
    "revenue_paise": "174524965",
    "contribution_paise": "91238289",
    "revenue_share": "0.25087694392942806362",
    "contribution_margin": "0.52278073225798956613"
  }
]
```

Interpretation: A greater share in a lower-contribution channel can dilute blended margin even if sales rise.

Recommended action: Separate mix, fees, returns and discount hypotheses before changing spend.
