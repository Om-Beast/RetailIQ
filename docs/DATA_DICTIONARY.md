# Data dictionary

All money is integer INR paise. 100 paise = INR 1. Dates are calendar dates. No personal customer data.

## dim_supplier
Grain: One supplier. Primary key: supplier_id.

| Column | PostgreSQL type | Meaning |
|---|---|---|
| supplier_id | BIGINT | Foreign key / identifier |
| supplier | TEXT | supplier |
| lead_time_days | BIGINT | lead time days |
| moq | BIGINT | moq |

## dim_channel
Grain: One sales channel. Primary key: channel_id.

| Column | PostgreSQL type | Meaning |
|---|---|---|
| channel_id | BIGINT | Foreign key / identifier |
| channel | TEXT | channel |
| fee_rate | DOUBLE PRECISION | See metric definitions |
| shipping_paise | BIGINT | Integer INR paise |
| base_return_rate | DOUBLE PRECISION | See metric definitions |

## dim_warehouse
Grain: One fulfilment centre. Primary key: warehouse_id.

| Column | PostgreSQL type | Meaning |
|---|---|---|
| warehouse_id | BIGINT | Foreign key / identifier |
| warehouse | TEXT | warehouse |
| region | TEXT | region |

## dim_customer
Grain: One synthetic customer. Primary key: customer_id.

| Column | PostgreSQL type | Meaning |
|---|---|---|
| customer_id | BIGINT | Foreign key / identifier |
| customer | TEXT | customer |
| region | TEXT | region |
| acquired_date | DATE | Calendar date |

## dim_date
Grain: One calendar day. Primary key: date_key.

| Column | PostgreSQL type | Meaning |
|---|---|---|
| date_key | DATE | Calendar date |
| year | BIGINT | year |
| month | BIGINT | month |
| month_start | DATE | Calendar date |
| week_start | DATE | Calendar date |
| day_of_week | BIGINT | day of week |
| is_weekend | BIGINT | is weekend |

## dim_promotion
Grain: One promotion rule. Primary key: promotion_id.

| Column | PostgreSQL type | Meaning |
|---|---|---|
| promotion_id | BIGINT | Foreign key / identifier |
| promotion | TEXT | promotion |

## dim_product
Grain: One size/color SKU. Primary key: product_id.

| Column | PostgreSQL type | Meaning |
|---|---|---|
| product_id | BIGINT | Foreign key / identifier |
| sku | TEXT | sku |
| product | TEXT | product |
| category | TEXT | category |
| size | TEXT | size |
| color | TEXT | color |
| style_id | BIGINT | Foreign key / identifier |
| supplier_id | BIGINT | Foreign key / identifier |
| launch_date | DATE | Calendar date |
| list_price_paise | BIGINT | Integer INR paise |
| unit_cost_paise | BIGINT | Integer INR paise |
| demand_weight | DOUBLE PRECISION | demand weight |
| simulation_pattern | TEXT | simulation pattern |

## fact_sales
Grain: One attempted order line, enriched once with observed return totals. Primary key: line_id.

| Column | PostgreSQL type | Meaning |
|---|---|---|
| line_id | BIGINT | Foreign key / identifier |
| order_id | BIGINT | Foreign key / identifier |
| order_date | DATE | Calendar date |
| product_id | BIGINT | Foreign key / identifier |
| customer_id | BIGINT | Foreign key / identifier |
| channel_id | BIGINT | Foreign key / identifier |
| warehouse_id | BIGINT | Foreign key / identifier |
| promotion_id | BIGINT | Foreign key / identifier |
| status | TEXT | status |
| ordered_qty | BIGINT | ordered qty |
| fulfilled_qty | BIGINT | fulfilled qty |
| unit_price_paise | BIGINT | Integer INR paise |
| unit_cost_paise | BIGINT | Integer INR paise |
| discount_rate | DOUBLE PRECISION | See metric definitions |
| gross_sales_paise | BIGINT | Integer INR paise |
| discount_paise | BIGINT | Integer INR paise |
| net_sales_paise | BIGINT | Integer INR paise |
| channel_fee_paise | BIGINT | Integer INR paise |
| shipping_paise | BIGINT | Integer INR paise |
| returned_qty | BIGINT | returned qty |
| resalable_qty | BIGINT | resalable qty |
| refund_paise | BIGINT | Integer INR paise |
| recovered_cogs_paise | BIGINT | Integer INR paise |
| return_cost_paise | BIGINT | Integer INR paise |
| net_units | BIGINT | net units |
| net_revenue_paise | BIGINT | Integer INR paise |
| cogs_paise | BIGINT | Integer INR paise |
| gross_profit_paise | BIGINT | Integer INR paise |
| contribution_paise | BIGINT | Integer INR paise |

## fact_returns
Grain: One partial return event for an order line. Primary key: return_id.

| Column | PostgreSQL type | Meaning |
|---|---|---|
| return_id | BIGINT | Foreign key / identifier |
| line_id | BIGINT | Foreign key / identifier |
| product_id | BIGINT | Foreign key / identifier |
| channel_id | BIGINT | Foreign key / identifier |
| warehouse_id | BIGINT | Foreign key / identifier |
| order_date | DATE | Calendar date |
| return_date | DATE | Calendar date |
| returned_qty | BIGINT | returned qty |
| resalable_qty | BIGINT | resalable qty |
| refund_paise | BIGINT | Integer INR paise |
| recovered_cogs_paise | BIGINT | Integer INR paise |
| return_cost_paise | BIGINT | Integer INR paise |
| reason | TEXT | reason |

## fact_inventory_snapshot
Grain: One sampled day / SKU / warehouse. Primary key: snapshot_date, product_id, warehouse_id.

| Column | PostgreSQL type | Meaning |
|---|---|---|
| snapshot_date | DATE | Calendar date |
| product_id | BIGINT | Foreign key / identifier |
| warehouse_id | BIGINT | Foreign key / identifier |
| on_hand_qty | BIGINT | on hand qty |
| reserved_qty | BIGINT | reserved qty |
| on_order_qty | BIGINT | on order qty |
| inventory_value_paise | BIGINT | Integer INR paise |
| age_0_30 | BIGINT | age 0 30 |
| age_31_60 | BIGINT | age 31 60 |
| age_61_90 | BIGINT | age 61 90 |
| age_91_180 | BIGINT | age 91 180 |
| age_180_plus | BIGINT | age 180 plus |

## fact_inventory_movements
Grain: One signed stock movement / original receipt allocation. Primary key: movement_id.

| Column | PostgreSQL type | Meaning |
|---|---|---|
| movement_id | BIGINT | Foreign key / identifier |
| product_id | BIGINT | Foreign key / identifier |
| warehouse_id | BIGINT | Foreign key / identifier |
| movement_date | DATE | Calendar date |
| movement_type | TEXT | movement type |
| quantity | BIGINT | quantity |
| original_receipt_date | DATE | Calendar date |
| reference_id | TEXT | Foreign key / identifier |

## fact_purchase_orders
Grain: One SKU / warehouse purchase order. Primary key: po_id.

| Column | PostgreSQL type | Meaning |
|---|---|---|
| po_id | BIGINT | Foreign key / identifier |
| product_id | BIGINT | Foreign key / identifier |
| warehouse_id | BIGINT | Foreign key / identifier |
| supplier_id | BIGINT | Foreign key / identifier |
| ordered_date | DATE | Calendar date |
| expected_date | DATE | Calendar date |
| receipt_date | DATE | Calendar date |
| ordered_qty | BIGINT | ordered qty |
| received_qty | BIGINT | received qty |
| unit_cost_paise | BIGINT | Integer INR paise |
| status | TEXT | status |

## fact_sales_targets
Grain: One month / channel / category / warehouse plan. Primary key: month_start, channel_id, category, warehouse_id.

| Column | PostgreSQL type | Meaning |
|---|---|---|
| month_start | DATE | Calendar date |
| channel_id | BIGINT | Foreign key / identifier |
| category | TEXT | category |
| warehouse_id | BIGINT | Foreign key / identifier |
| target_revenue_paise | BIGINT | Integer INR paise |
| target_margin | DOUBLE PRECISION | See metric definitions |

## inventory_receipt_layers
Grain: One remaining original receipt allocation at final cutoff. Primary key: layer_id.

| Column | PostgreSQL type | Meaning |
|---|---|---|
| layer_id | BIGINT | Foreign key / identifier |
| product_id | BIGINT | Foreign key / identifier |
| warehouse_id | BIGINT | Foreign key / identifier |
| original_receipt_date | DATE | Calendar date |
| remaining_qty | BIGINT | remaining qty |
| unit_cost_paise | BIGINT | Integer INR paise |
