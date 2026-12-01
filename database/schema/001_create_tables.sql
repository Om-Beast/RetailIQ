-- PostgreSQL 16+; amounts use BIGINT paise. Load in the documented dependency order.

BEGIN;

CREATE TABLE IF NOT EXISTS dim_supplier (
    supplier_id BIGINT NOT NULL,
    supplier TEXT NOT NULL,
    lead_time_days BIGINT NOT NULL,
    moq BIGINT NOT NULL,
    PRIMARY KEY (supplier_id)
);

CREATE TABLE IF NOT EXISTS dim_channel (
    channel_id BIGINT NOT NULL,
    channel TEXT NOT NULL,
    fee_rate DOUBLE PRECISION NOT NULL,
    shipping_paise BIGINT NOT NULL,
    base_return_rate DOUBLE PRECISION NOT NULL,
    PRIMARY KEY (channel_id)
);

CREATE TABLE IF NOT EXISTS dim_warehouse (
    warehouse_id BIGINT NOT NULL,
    warehouse TEXT NOT NULL,
    region TEXT NOT NULL,
    PRIMARY KEY (warehouse_id)
);

CREATE TABLE IF NOT EXISTS dim_customer (
    customer_id BIGINT NOT NULL,
    customer TEXT NOT NULL,
    region TEXT NOT NULL,
    acquired_date DATE,
    PRIMARY KEY (customer_id)
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_key DATE NOT NULL,
    year BIGINT NOT NULL,
    month BIGINT NOT NULL,
    month_start DATE NOT NULL,
    week_start DATE NOT NULL,
    day_of_week BIGINT NOT NULL,
    is_weekend BIGINT NOT NULL,
    PRIMARY KEY (date_key)
);

CREATE TABLE IF NOT EXISTS dim_promotion (
    promotion_id BIGINT NOT NULL,
    promotion TEXT NOT NULL,
    PRIMARY KEY (promotion_id)
);

CREATE TABLE IF NOT EXISTS dim_product (
    product_id BIGINT NOT NULL,
    sku TEXT NOT NULL,
    product TEXT NOT NULL,
    category TEXT NOT NULL,
    size TEXT NOT NULL,
    color TEXT NOT NULL,
    style_id BIGINT NOT NULL,
    supplier_id BIGINT NOT NULL,
    launch_date DATE NOT NULL,
    list_price_paise BIGINT NOT NULL,
    unit_cost_paise BIGINT NOT NULL,
    demand_weight DOUBLE PRECISION NOT NULL,
    simulation_pattern TEXT NOT NULL,
    PRIMARY KEY (product_id),
    UNIQUE (sku),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (supplier_id) REFERENCES dim_supplier(supplier_id)
);

CREATE TABLE IF NOT EXISTS fact_sales (
    line_id BIGINT NOT NULL,
    order_id BIGINT NOT NULL,
    order_date DATE NOT NULL,
    product_id BIGINT NOT NULL,
    customer_id BIGINT NOT NULL,
    channel_id BIGINT NOT NULL,
    warehouse_id BIGINT NOT NULL,
    promotion_id BIGINT NOT NULL,
    status TEXT NOT NULL,
    ordered_qty BIGINT NOT NULL,
    fulfilled_qty BIGINT NOT NULL,
    unit_price_paise BIGINT NOT NULL,
    unit_cost_paise BIGINT NOT NULL,
    discount_rate DOUBLE PRECISION NOT NULL,
    gross_sales_paise BIGINT NOT NULL,
    discount_paise BIGINT NOT NULL,
    net_sales_paise BIGINT NOT NULL,
    channel_fee_paise BIGINT NOT NULL,
    shipping_paise BIGINT NOT NULL,
    returned_qty BIGINT NOT NULL,
    resalable_qty BIGINT NOT NULL,
    refund_paise BIGINT NOT NULL,
    recovered_cogs_paise BIGINT NOT NULL,
    return_cost_paise BIGINT NOT NULL,
    net_units BIGINT NOT NULL,
    net_revenue_paise BIGINT NOT NULL,
    cogs_paise BIGINT NOT NULL,
    gross_profit_paise BIGINT NOT NULL,
    contribution_paise BIGINT NOT NULL,
    PRIMARY KEY (line_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (customer_id) REFERENCES dim_customer(customer_id),
    FOREIGN KEY (channel_id) REFERENCES dim_channel(channel_id),
    FOREIGN KEY (warehouse_id) REFERENCES dim_warehouse(warehouse_id),
    FOREIGN KEY (promotion_id) REFERENCES dim_promotion(promotion_id),
    FOREIGN KEY (order_date) REFERENCES dim_date(date_key),
    CHECK (status IN ('fulfilled','cancelled','stockout')),
    CHECK (ordered_qty > 0 AND fulfilled_qty BETWEEN 0 AND ordered_qty),
    CHECK (discount_rate BETWEEN 0 AND 1),
    CHECK (unit_price_paise >= 0 AND unit_cost_paise >= 0),
    CHECK (returned_qty BETWEEN 0 AND fulfilled_qty),
    CHECK (net_revenue_paise = gross_sales_paise - discount_paise - refund_paise),
    CHECK (gross_profit_paise = net_revenue_paise - cogs_paise),
    CHECK (contribution_paise = gross_profit_paise - channel_fee_paise - shipping_paise - return_cost_paise)
);

CREATE TABLE IF NOT EXISTS fact_returns (
    return_id BIGINT NOT NULL,
    line_id BIGINT NOT NULL,
    product_id BIGINT NOT NULL,
    channel_id BIGINT NOT NULL,
    warehouse_id BIGINT NOT NULL,
    order_date DATE NOT NULL,
    return_date DATE NOT NULL,
    returned_qty BIGINT NOT NULL,
    resalable_qty BIGINT NOT NULL,
    refund_paise BIGINT NOT NULL,
    recovered_cogs_paise BIGINT NOT NULL,
    return_cost_paise BIGINT NOT NULL,
    reason TEXT NOT NULL,
    PRIMARY KEY (return_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (channel_id) REFERENCES dim_channel(channel_id),
    FOREIGN KEY (warehouse_id) REFERENCES dim_warehouse(warehouse_id),
    FOREIGN KEY (line_id) REFERENCES fact_sales(line_id),
    CHECK (returned_qty > 0 AND resalable_qty BETWEEN 0 AND returned_qty),
    CHECK (return_date >= order_date)
);

CREATE TABLE IF NOT EXISTS fact_inventory_snapshot (
    snapshot_date DATE NOT NULL,
    product_id BIGINT NOT NULL,
    warehouse_id BIGINT NOT NULL,
    on_hand_qty BIGINT NOT NULL,
    reserved_qty BIGINT NOT NULL,
    on_order_qty BIGINT NOT NULL,
    inventory_value_paise BIGINT NOT NULL,
    age_0_30 BIGINT NOT NULL,
    age_31_60 BIGINT NOT NULL,
    age_61_90 BIGINT NOT NULL,
    age_91_180 BIGINT NOT NULL,
    age_180_plus BIGINT NOT NULL,
    PRIMARY KEY (snapshot_date, product_id, warehouse_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (warehouse_id) REFERENCES dim_warehouse(warehouse_id),
    CHECK (on_hand_qty >= 0 AND reserved_qty BETWEEN 0 AND on_hand_qty AND on_order_qty >= 0),
    CHECK (on_hand_qty = age_0_30 + age_31_60 + age_61_90 + age_91_180 + age_180_plus)
);

CREATE TABLE IF NOT EXISTS fact_inventory_movements (
    movement_id BIGINT NOT NULL,
    product_id BIGINT NOT NULL,
    warehouse_id BIGINT NOT NULL,
    movement_date DATE NOT NULL,
    movement_type TEXT NOT NULL,
    quantity BIGINT NOT NULL,
    original_receipt_date DATE NOT NULL,
    reference_id TEXT NOT NULL,
    PRIMARY KEY (movement_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (warehouse_id) REFERENCES dim_warehouse(warehouse_id)
);

CREATE TABLE IF NOT EXISTS fact_purchase_orders (
    po_id BIGINT NOT NULL,
    product_id BIGINT NOT NULL,
    warehouse_id BIGINT NOT NULL,
    supplier_id BIGINT NOT NULL,
    ordered_date DATE NOT NULL,
    expected_date DATE NOT NULL,
    receipt_date DATE NOT NULL,
    ordered_qty BIGINT NOT NULL,
    received_qty BIGINT NOT NULL,
    unit_cost_paise BIGINT NOT NULL,
    status TEXT NOT NULL,
    PRIMARY KEY (po_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (supplier_id) REFERENCES dim_supplier(supplier_id),
    FOREIGN KEY (warehouse_id) REFERENCES dim_warehouse(warehouse_id),
    CHECK (ordered_qty > 0 AND received_qty BETWEEN 0 AND ordered_qty),
    CHECK (receipt_date >= ordered_date)
);

CREATE TABLE IF NOT EXISTS fact_sales_targets (
    month_start DATE NOT NULL,
    channel_id BIGINT NOT NULL,
    category TEXT NOT NULL,
    warehouse_id BIGINT NOT NULL,
    target_revenue_paise BIGINT NOT NULL,
    target_margin DOUBLE PRECISION NOT NULL,
    PRIMARY KEY (month_start, channel_id, category, warehouse_id),
    FOREIGN KEY (channel_id) REFERENCES dim_channel(channel_id),
    FOREIGN KEY (warehouse_id) REFERENCES dim_warehouse(warehouse_id)
);

CREATE TABLE IF NOT EXISTS inventory_receipt_layers (
    layer_id BIGINT NOT NULL,
    product_id BIGINT NOT NULL,
    warehouse_id BIGINT NOT NULL,
    original_receipt_date DATE NOT NULL,
    remaining_qty BIGINT NOT NULL,
    unit_cost_paise BIGINT NOT NULL,
    PRIMARY KEY (layer_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (warehouse_id) REFERENCES dim_warehouse(warehouse_id),
    CHECK (remaining_qty > 0 AND unit_cost_paise >= 0)
);

CREATE INDEX IF NOT EXISTS sales_date_channel_idx ON fact_sales(order_date, channel_id);

CREATE INDEX IF NOT EXISTS sales_sku_warehouse_idx ON fact_sales(product_id, warehouse_id, order_date);

CREATE INDEX IF NOT EXISTS returns_line_idx ON fact_returns(line_id);

CREATE INDEX IF NOT EXISTS movements_sku_date_idx ON fact_inventory_movements(product_id, warehouse_id, movement_date);

CREATE INDEX IF NOT EXISTS snapshot_date_idx ON fact_inventory_snapshot(snapshot_date);

COMMIT;