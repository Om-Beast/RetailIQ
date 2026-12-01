"""Emit explicit PostgreSQL DDL, CSV loading order and data dictionary."""
from pathlib import Path
import json
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
TABLES=['dim_supplier','dim_channel','dim_warehouse','dim_customer','dim_date','dim_promotion','dim_product','fact_sales','fact_returns','fact_inventory_snapshot','fact_inventory_movements','fact_purchase_orders','fact_sales_targets','inventory_receipt_layers']
PK={'dim_supplier':['supplier_id'],'dim_channel':['channel_id'],'dim_warehouse':['warehouse_id'],'dim_customer':['customer_id'],'dim_date':['date_key'],'dim_promotion':['promotion_id'],'dim_product':['product_id'],'fact_sales':['line_id'],'fact_returns':['return_id'],'fact_inventory_snapshot':['snapshot_date','product_id','warehouse_id'],'fact_inventory_movements':['movement_id'],'fact_purchase_orders':['po_id'],'fact_sales_targets':['month_start','channel_id','category','warehouse_id'],'inventory_receipt_layers':['layer_id']}
GRAIN={'dim_product':'One size/color SKU','dim_customer':'One synthetic customer','dim_date':'One calendar day','dim_channel':'One sales channel','dim_warehouse':'One fulfilment centre','dim_supplier':'One supplier','dim_promotion':'One promotion rule','fact_sales':'One attempted order line, enriched once with observed return totals','fact_returns':'One partial return event for an order line','fact_inventory_snapshot':'One sampled day / SKU / warehouse','fact_inventory_movements':'One signed stock movement / original receipt allocation','fact_purchase_orders':'One SKU / warehouse purchase order','fact_sales_targets':'One month / channel / category / warehouse plan','inventory_receipt_layers':'One remaining original receipt allocation at final cutoff'}


def make_schema():
    (ROOT/'docs').mkdir(parents=True,exist_ok=True)
    output=ROOT/'database/schema';output.mkdir(parents=True,exist_ok=True)
    statements=['-- PostgreSQL 16+; amounts use BIGINT paise. Load in the documented dependency order.','BEGIN;']
    dictionary=['# Data dictionary','', 'All money is integer INR paise. 100 paise = INR 1. Dates are calendar dates. No personal customer data.','']
    for table in TABLES:
        frame=pd.read_csv(ROOT/f'data/processed/{table}.csv',low_memory=False)
        cols=[];dictionary += [f'## {table}',f'Grain: {GRAIN[table]}. Primary key: {", ".join(PK[table])}.','','| Column | PostgreSQL type | Meaning |','|---|---|---|']
        for c in frame.columns:
            typ='BIGINT' if pd.api.types.is_integer_dtype(frame[c]) else 'DOUBLE PRECISION' if pd.api.types.is_float_dtype(frame[c]) else 'TEXT'
            if c.endswith('_date') or c in ['date_key','month_start','week_start']:typ='DATE'
            nullable=c=='acquired_date'
            cols.append(f'    {c} {typ}'+('' if nullable else ' NOT NULL'))
            meaning=('Integer INR paise' if c.endswith('_paise') else 'Calendar date' if typ=='DATE' else 'Foreign key / identifier' if c.endswith('_id') else 'See metric definitions' if any(x in c for x in ['rate','margin']) else c.replace('_',' '))
            dictionary.append(f'| {c} | {typ} | {meaning} |')
        cols.append('    PRIMARY KEY ('+', '.join(PK[table])+')')
        if table=='dim_product':cols.append('    UNIQUE (sku)')
        if table not in ['dim_date','dim_customer','dim_supplier','dim_channel','dim_warehouse','dim_promotion']:
            for fk,dim in [('product_id','dim_product'),('customer_id','dim_customer'),('supplier_id','dim_supplier'),('channel_id','dim_channel'),('warehouse_id','dim_warehouse'),('promotion_id','dim_promotion')]:
                if fk in frame.columns:cols.append(f'    FOREIGN KEY ({fk}) REFERENCES {dim}({fk})')
        if table=='fact_sales':
            cols += ['    FOREIGN KEY (order_date) REFERENCES dim_date(date_key)',"    CHECK (status IN ('fulfilled','cancelled','stockout'))",'    CHECK (ordered_qty > 0 AND fulfilled_qty BETWEEN 0 AND ordered_qty)','    CHECK (discount_rate BETWEEN 0 AND 1)','    CHECK (unit_price_paise >= 0 AND unit_cost_paise >= 0)','    CHECK (returned_qty BETWEEN 0 AND fulfilled_qty)','    CHECK (net_revenue_paise = gross_sales_paise - discount_paise - refund_paise)','    CHECK (gross_profit_paise = net_revenue_paise - cogs_paise)','    CHECK (contribution_paise = gross_profit_paise - channel_fee_paise - shipping_paise - return_cost_paise)']
        if table=='fact_returns':cols+=['    FOREIGN KEY (line_id) REFERENCES fact_sales(line_id)','    CHECK (returned_qty > 0 AND resalable_qty BETWEEN 0 AND returned_qty)','    CHECK (return_date >= order_date)']
        if table=='fact_inventory_snapshot':cols+=['    CHECK (on_hand_qty >= 0 AND reserved_qty BETWEEN 0 AND on_hand_qty AND on_order_qty >= 0)','    CHECK (on_hand_qty = age_0_30 + age_31_60 + age_61_90 + age_91_180 + age_180_plus)']
        if table=='inventory_receipt_layers':cols+=['    CHECK (remaining_qty > 0 AND unit_cost_paise >= 0)']
        if table=='fact_purchase_orders':cols+=['    CHECK (ordered_qty > 0 AND received_qty BETWEEN 0 AND ordered_qty)','    CHECK (receipt_date >= ordered_date)']
        statements.append(f'CREATE TABLE IF NOT EXISTS {table} (\n'+',\n'.join(cols)+'\n);')
        dictionary.append('')
    statements+=['CREATE INDEX IF NOT EXISTS sales_date_channel_idx ON fact_sales(order_date, channel_id);','CREATE INDEX IF NOT EXISTS sales_sku_warehouse_idx ON fact_sales(product_id, warehouse_id, order_date);','CREATE INDEX IF NOT EXISTS returns_line_idx ON fact_returns(line_id);','CREATE INDEX IF NOT EXISTS movements_sku_date_idx ON fact_inventory_movements(product_id, warehouse_id, movement_date);','CREATE INDEX IF NOT EXISTS snapshot_date_idx ON fact_inventory_snapshot(snapshot_date);','COMMIT;']
    (output/'001_create_tables.sql').write_text('\n\n'.join(statements))
    load=['-- Run psql from the RetailIQ project root. Entire refresh is transactional.','\\set ON_ERROR_STOP on','BEGIN;','TRUNCATE '+', '.join(reversed(TABLES))+' CASCADE;']
    for table in TABLES:load.append(f"\\copy {table} FROM 'data/processed/{table}.csv' WITH (FORMAT CSV, HEADER TRUE, NULL '')")
    load.append('COMMIT;');(ROOT/'database/load.sql').write_text('\n'.join(load)+'\n')
    (ROOT/'docs/DATA_DICTIONARY.md').write_text('\n'.join(dictionary))
    (output/'table_order.json').write_text(json.dumps(TABLES))


if __name__=='__main__':make_schema()
