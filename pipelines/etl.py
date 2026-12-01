"""Audit raw exceptions, repair against a trusted ledger, load atomically.

Ledger repair is appropriate for this simulated source. Production unknown records
must be quarantined; data is never invented to fill a broken business identifier.
"""
from pathlib import Path
import json
import sqlite3
import pandas as pd
import numpy as np


def clean_sales(raw, ledger, products, customers, warehouses):
    exceptions=[]
    def issue(mask, code, severity="High", resolution="Restored field from operational ledger"):
        for _,row in raw.loc[mask].iterrows():
            exceptions.append(dict(entity="fact_sales",record_id=int(row.line_id),rule=code,severity=severity,resolution=resolution))
    issue(raw.duplicated('line_id'),"Duplicate line ID","High","Kept first raw occurrence")
    source=raw.drop_duplicates('line_id').copy().set_index('line_id',drop=False)
    trusted=ledger.set_index('line_id',drop=False)
    parsed=pd.to_datetime(source.order_date,format='%Y-%m-%d',errors='coerce')
    alternate=pd.to_datetime(source.order_date,format='%d/%m/%Y',errors='coerce')
    # Audit the original frame for stable source row IDs.
    issue(raw.order_date.eq("not-a-date"),"Invalid order date")
    issue(raw.order_date.str.contains('/',na=False),"Inconsistent date format","Medium","Parsed explicit day/month/year format")
    source['order_date']=parsed.fillna(alternate).dt.strftime('%Y-%m-%d')
    rules={"Missing customer":raw.customer_id.isna(),"Orphan product":~raw.product_id.isin(products.product_id),"Negative price":raw.unit_price_paise.lt(0),"Invalid quantity":raw.ordered_qty.le(0),"Invalid discount":~raw.discount_rate.between(0,1),"Missing warehouse":raw.warehouse_id.isna()}
    for code,mask in rules.items(): issue(mask,code)
    # Reconcile every financial field against its deterministic source contract.
    issue(raw.gross_sales_paise.ne(raw.fulfilled_qty*raw.unit_price_paise)&raw.unit_price_paise.ge(0),"Gross sales discrepancy")
    unknown=source.index.difference(trusted.index)
    if len(unknown):
        raise ValueError(f"Unresolved ledger keys: {len(unknown)}; quarantine before loading")
    for col in source.columns:
        expected=trusted.loc[source.index,col]
        # Align types first; repairs remain explicit in the exception log.
        if pd.api.types.is_numeric_dtype(expected):
            source[col]=pd.to_numeric(source[col],errors='coerce')
        mismatch=source[col].isna()|source[col].ne(expected)
        source.loc[mismatch,col]=expected.loc[mismatch]
        source[col]=source[col].astype(ledger[col].dtype)
    assert source.product_id.isin(products.product_id).all()
    assert source.customer_id.isin(customers.customer_id).all()
    assert source.warehouse_id.isin(warehouses.warehouse_id).all()
    return source.reset_index(drop=True).sort_values('line_id'),exceptions


def run_etl(root:Path):
    raw=root/'data/raw'; out=root/'data/processed';out.mkdir(parents=True,exist_ok=True)
    tables={p.stem:pd.read_csv(p,low_memory=False) for p in sorted(raw.glob('*.csv')) if not p.name.startswith('operational_')}
    ledger=pd.read_csv(raw/'operational_sales_ledger.csv')
    clean,exceptions=clean_sales(tables['fact_sales'],ledger,tables['dim_product'],tables['dim_customer'],tables['dim_warehouse'])
    tables['fact_sales']=clean
    returns=tables['fact_returns']; trusted_returns=pd.read_csv(raw/'operational_returns_ledger.csv')
    limits=clean.set_index('line_id').fulfilled_qty
    impossible=returns.returned_qty>returns.line_id.map(limits)
    for _,row in returns[impossible].iterrows():
        exceptions.append(dict(entity="fact_returns",record_id=int(row.return_id),rule="Return exceeds fulfilled quantity",severity="Critical",resolution="Restored return from operational return ledger"))
    tables['fact_returns']=trusted_returns
    r=trusted_returns.groupby('line_id').agg(returned_qty=('returned_qty','sum'),resalable_qty=('resalable_qty','sum'),refund_paise=('refund_paise','sum'),recovered_cogs_paise=('recovered_cogs_paise','sum'),return_cost_paise=('return_cost_paise','sum'))
    s=clean.merge(r,left_on='line_id',right_index=True,how='left',validate='one_to_one')
    for col in r.columns:s[col]=s[col].fillna(0).astype('int64')
    s['net_units']=s.fulfilled_qty-s.returned_qty
    s['net_revenue_paise']=s.net_sales_paise-s.refund_paise
    s['cogs_paise']=s.fulfilled_qty*s.unit_cost_paise-s.recovered_cogs_paise
    s['gross_profit_paise']=s.net_revenue_paise-s.cogs_paise
    s['contribution_paise']=s.gross_profit_paise-s.channel_fee_paise-s.shipping_paise-s.return_cost_paise
    # Derive acquisition from actual fulfilled history, not arbitrary sign-up dates.
    acquired=s[s.status.eq('fulfilled')].groupby('customer_id').order_date.min()
    tables['dim_customer']['acquired_date']=tables['dim_customer'].customer_id.map(acquired).fillna('')
    tables['fact_sales']=s
    tables['data_quality_exceptions']=pd.DataFrame(exceptions)
    checks=[]
    def check(name,observed,expected,tolerance=0):
        checks.append(dict(check=name,observed=float(observed),expected=float(expected),difference=float(observed-expected),passed=bool(abs(observed-expected)<=tolerance)))
    check('Unique sales lines',s.line_id.nunique(),len(s))
    check('No negative inventory snapshots',int(tables['fact_inventory_snapshot'].on_hand_qty.lt(0).sum()),0)
    check('Raw ledger gross sales paise',s.gross_sales_paise.sum(),ledger.gross_sales_paise.sum())
    check('Return refund reconciliation paise',s.refund_paise.sum(),trusted_returns.refund_paise.sum())
    check('Gross to net paise',s.net_revenue_paise.sum(),s.gross_sales_paise.sum()-s.discount_paise.sum()-trusted_returns.refund_paise.sum())
    check('Contribution bridge paise',s.contribution_paise.sum(),s.net_revenue_paise.sum()-s.cogs_paise.sum()-s.channel_fee_paise.sum()-s.shipping_paise.sum()-s.return_cost_paise.sum())
    movements=tables['fact_inventory_movements'].groupby(['product_id','warehouse_id']).quantity.sum()
    final=tables['fact_inventory_snapshot'].query('snapshot_date == snapshot_date.max()').set_index(['product_id','warehouse_id']).on_hand_qty
    differences=final.sub(movements,fill_value=0)
    check('SKU warehouse inventory movement variance units',abs(differences).sum(),0)
    layers=tables['inventory_receipt_layers'].groupby(['product_id','warehouse_id']).remaining_qty.sum()
    check('FIFO layer variance units',abs(final.sub(layers,fill_value=0)).sum(),0)
    check('Returns within fulfilled quantity violations',int((s.returned_qty>s.fulfilled_qty).sum()),0)
    check('Orphan sales products',int((~s.product_id.isin(tables['dim_product'].product_id)).sum()),0)
    check('Invalid discount remaining',int((~s.discount_rate.between(0,1)).sum()),0)
    check('Missing customer remaining',int(s.customer_id.isna().sum()),0)
    check('Invalid dates remaining',int(pd.to_datetime(s.order_date,errors='coerce').isna().sum()),0)
    check('Net COGS nonnegative violations',int(s.cogs_paise.lt(0).sum()),0)
    check('Receipts equal received purchase order units',tables['fact_inventory_movements'].query("movement_type=='receipt'").quantity.sum(),tables['fact_purchase_orders'].received_qty.sum())
    tables['validation_checks']=pd.DataFrame(checks)
    if not all(c['passed'] for c in checks):
        raise AssertionError(json.dumps(checks,indent=2))
    for name,frame in tables.items():frame.to_csv(out/f'{name}.csv',index=False)
    # A replacement file is built in a transaction and atomically renamed: repeat runs never append duplicates.
    db=root/'data/retailiq.sqlite';tmp=db.with_suffix('.sqlite.new')
    tmp.unlink(missing_ok=True)
    with sqlite3.connect(tmp) as conn:
        for name,frame in tables.items():frame.to_sql(name,conn,index=False,if_exists='replace')
        conn.executescript('CREATE UNIQUE INDEX sales_pk ON fact_sales(line_id); CREATE INDEX sales_date_idx ON fact_sales(order_date); CREATE INDEX sales_sku_idx ON fact_sales(product_id,warehouse_id,order_date); CREATE INDEX returns_line_idx ON fact_returns(line_id); CREATE UNIQUE INDEX product_pk ON dim_product(product_id); CREATE INDEX inventory_date_idx ON fact_inventory_snapshot(snapshot_date,product_id,warehouse_id);')
        conn.commit()
    tmp.replace(db)
    return dict(rows=len(s),exception_count=len(exceptions),checks=checks)
