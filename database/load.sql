-- Run psql from the RetailIQ project root. Entire refresh is transactional.
\set ON_ERROR_STOP on
BEGIN;
TRUNCATE inventory_receipt_layers, fact_sales_targets, fact_purchase_orders, fact_inventory_movements, fact_inventory_snapshot, fact_returns, fact_sales, dim_product, dim_promotion, dim_date, dim_customer, dim_warehouse, dim_channel, dim_supplier CASCADE;
\copy dim_supplier FROM 'data/processed/dim_supplier.csv' WITH (FORMAT CSV, HEADER TRUE, NULL '')
\copy dim_channel FROM 'data/processed/dim_channel.csv' WITH (FORMAT CSV, HEADER TRUE, NULL '')
\copy dim_warehouse FROM 'data/processed/dim_warehouse.csv' WITH (FORMAT CSV, HEADER TRUE, NULL '')
\copy dim_customer FROM 'data/processed/dim_customer.csv' WITH (FORMAT CSV, HEADER TRUE, NULL '')
\copy dim_date FROM 'data/processed/dim_date.csv' WITH (FORMAT CSV, HEADER TRUE, NULL '')
\copy dim_promotion FROM 'data/processed/dim_promotion.csv' WITH (FORMAT CSV, HEADER TRUE, NULL '')
\copy dim_product FROM 'data/processed/dim_product.csv' WITH (FORMAT CSV, HEADER TRUE, NULL '')
\copy fact_sales FROM 'data/processed/fact_sales.csv' WITH (FORMAT CSV, HEADER TRUE, NULL '')
\copy fact_returns FROM 'data/processed/fact_returns.csv' WITH (FORMAT CSV, HEADER TRUE, NULL '')
\copy fact_inventory_snapshot FROM 'data/processed/fact_inventory_snapshot.csv' WITH (FORMAT CSV, HEADER TRUE, NULL '')
\copy fact_inventory_movements FROM 'data/processed/fact_inventory_movements.csv' WITH (FORMAT CSV, HEADER TRUE, NULL '')
\copy fact_purchase_orders FROM 'data/processed/fact_purchase_orders.csv' WITH (FORMAT CSV, HEADER TRUE, NULL '')
\copy fact_sales_targets FROM 'data/processed/fact_sales_targets.csv' WITH (FORMAT CSV, HEADER TRUE, NULL '')
\copy inventory_receipt_layers FROM 'data/processed/inventory_receipt_layers.csv' WITH (FORMAT CSV, HEADER TRUE, NULL '')
COMMIT;
