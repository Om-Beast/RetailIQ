"""One-command data build, reconciliation and static demo publication."""
from __future__ import annotations
from pathlib import Path
from datetime import date
import argparse
import json
import time
import shutil
import numpy as np
import pandas as pd
from pipelines.generate import generate, START, END
from pipelines.etl import run_etl
from analytics.metrics import load_sales,kpis,group_sales,inventory,customer_rfm,recommendations,targets
from analytics.forecast import forecast_categories

ROOT=Path(__file__).resolve().parents[1]


def records(frame):
    return json.loads(frame.to_json(orient='records'))


def write_json(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,separators=(',',':'),allow_nan=False),encoding='utf-8')


def build(regenerate=True):
    t=time.perf_counter()
    if regenerate:generate(ROOT)
    audit=run_etl(ROOT)
    s=load_sales(ROOT);p=ROOT/'data/processed';public=ROOT/'frontend/public/data';public.mkdir(parents=True,exist_ok=True)
    fore,scores=forecast_categories(s,str(START),str(END));fore.to_csv(p/'forecast_daily.csv',index=False);scores.to_csv(p/'forecast_scores.csv',index=False)
    inv=inventory(ROOT,s,END);inv.to_csv(p/'inventory_analysis.csv',index=False)
    prod=group_sales(s,['product_id','sku','product','category','size','color'])
    all_products=pd.read_csv(p/'dim_product.csv')[['product_id','sku','product','category','size','color']]
    missing=all_products[~all_products.product_id.isin(prod.product_id)].copy()
    if len(missing):
        for c in prod.columns:
            if c not in missing.columns:missing[c]=np.nan if c in ['gross_margin','contribution_margin','return_rate'] else 0
        prod=pd.concat([prod,missing[prod.columns]],ignore_index=True)
    prod=prod.sort_values('net_revenue_paise',ascending=False)
    prod['cumulative_share']=prod.net_revenue_paise.cumsum()/prod.net_revenue_paise.sum()
    prod['abc']=np.select([prod.cumulative_share.shift(1,fill_value=0).lt(.8),prod.cumulative_share.shift(1,fill_value=0).lt(.95)],['A','B'],default='C')
    prod.to_csv(p/'product_analysis.csv',index=False)
    channel=group_sales(s,['channel_id','channel']);channel.to_csv(p/'channel_analysis.csv',index=False)
    category=group_sales(s,['category']);category.to_csv(p/'category_analysis.csv',index=False)
    daily=group_sales(s,['order_date']);daily.to_csv(p/'daily_sales_analysis.csv',index=False)
    s['month']=s.order_date.str[:7]
    monthly=group_sales(s,['month']);monthly.to_csv(p/'monthly_analysis.csv',index=False)
    weekly=group_sales(s.assign(week=pd.to_datetime(s.order_date).dt.to_period('W-SUN').dt.start_time.dt.strftime('%Y-%m-%d')),['week']);weekly.to_csv(p/'weekly_analysis.csv',index=False)
    rfm=customer_rfm(s,END);rfm.to_csv(p/'customer_rfm.csv',index=False)
    customer_order=s[s.fulfilled_qty.gt(0)][['customer_id','order_id','month']].drop_duplicates()
    first=customer_order.groupby('customer_id').month.min().rename('cohort')
    cohort=customer_order.join(first,on='customer_id').groupby(['cohort','month']).customer_id.nunique().reset_index(name='active_customers')
    cohort['cohort_size']=cohort.cohort.map(first.value_counts());cohort['retention']=cohort.active_customers/cohort.cohort_size
    cohort['period']=[(int(b[:4])-int(a[:4]))*12+int(b[5:])-int(a[5:]) for a,b in zip(cohort.cohort,cohort.month)]
    cohort.to_csv(p/'cohort_retention.csv',index=False)
    recs=recommendations(inv,prod,channel);write_json(p/'recommendations.json',recs)
    target=targets(ROOT,START,END);metrics=kpis(s);metrics['target_revenue_paise']=target;metrics['target_achievement']=metrics['net_revenue_paise']/target
    latest=s[s.order_date.ge('2026-11-01')];previous=s[s.order_date.between('2026-10-01','2026-10-31')];year=s[s.order_date.between('2025-11-01','2025-11-30')]
    metrics['latest_month_mom']=kpis(latest)['net_revenue_paise']/kpis(previous)['net_revenue_paise']-1
    metrics['latest_month_yoy']=kpis(latest)['net_revenue_paise']/kpis(year)['net_revenue_paise']-1
    summary=dict(kpis=metrics,inventory=dict(value_paise=int(inv.inventory_value_paise.sum()),units=int(inv.on_hand_qty.sum()),aged_capital_paise=int(inv.aged_capital_paise.sum()),dead_stock_value_paise=int(inv.dead_stock_value_paise.sum()),critical_skus=int(inv.query("priority=='Critical'").product_id.nunique()),reorder_units=int(inv.suggested_reorder_qty.sum())),channels=records(channel),categories=records(category),monthly=records(monthly),forecast_scores=records(scores),exceptions=audit['exception_count'],validation_checks=audit['checks'])
    write_json(p/'summary.json',summary)
    # Compact integer tuples avoid a repeated JSON key for every order line.
    cols=['day','order_id','product_id','customer_id','channel_id','warehouse_id','fulfilled_qty','net_units','gross_sales_paise','discount_paise','refund_paise','cogs_paise','channel_fee_paise','shipping_paise','return_cost_paise','status_code','promotion_id']
    compact=s.copy();compact['day']=(pd.to_datetime(compact.order_date)-pd.Timestamp(START)).dt.days;compact['status_code']=compact.status.map({'fulfilled':0,'cancelled':1,'stockout':2})
    write_json(public/'sales.json',dict(columns=cols,rows=compact[cols].astype('int64').values.tolist()))
    products=pd.read_csv(p/'dim_product.csv');products=products.drop(columns=['demand_weight','simulation_pattern'])
    snaps=pd.read_csv(p/'fact_inventory_snapshot.csv')
    invcols=['day','product_id','warehouse_id','on_hand_qty','on_order_qty','age_0_30','age_31_60','age_61_90','age_91_180','age_180_plus']
    snaps['day']=(pd.to_datetime(snaps.snapshot_date)-pd.Timestamp(START)).dt.days
    write_json(public/'inventory.json',dict(columns=invcols,rows=snaps[invcols].astype('int64').values.tolist()))
    # Movement and PO aggregates support operational drill-down without shipping the full ledger to every visitor.
    movements=pd.read_csv(p/'fact_inventory_movements.csv',low_memory=False);movements['month']=movements.movement_date.str[:7]
    mov=movements.groupby(['month','product_id','warehouse_id','movement_type']).quantity.sum().reset_index()
    movcols=list(mov.columns);write_json(public/'movements.json',dict(columns=movcols,rows=mov.values.tolist()))
    raw_manifest=json.loads((ROOT/'data/raw/generation_manifest.json').read_text())
    raw_manifest['customer_count']=raw_manifest.pop('customers')
    meta=dict(**raw_manifest,currency='INR',money_unit='paise',refresh_date='2026-11-30',products=records(products),customers=records(pd.read_csv(p/'dim_customer.csv')[['customer_id','region','acquired_date']]),suppliers=records(pd.read_csv(p/'dim_supplier.csv')),channels=records(pd.read_csv(p/'dim_channel.csv')),warehouses=records(pd.read_csv(p/'dim_warehouse.csv')),targets=records(pd.read_csv(p/'fact_sales_targets.csv')),forecast=records(fore),forecast_scores=records(scores),cohort=records(cohort),recommendations=recs,checks=audit['checks'],exceptions=records(pd.read_csv(p/'data_quality_exceptions.csv')),return_reasons=records(pd.read_csv(p/'fact_returns.csv').groupby(['product_id','channel_id','warehouse_id','reason']).agg(units=('returned_qty','sum'),refund_paise=('refund_paise','sum')).reset_index()),summary=summary)
    write_json(public/'meta.json',meta)
    # Each MIS data extract is independently reproducible; workbook generation consumes these exact sources.
    mis=ROOT/'reports/mis';mis.mkdir(parents=True,exist_ok=True)
    target_detail=pd.read_csv(p/'fact_sales_targets.csv')
    actual_detail=s.assign(month_start=s.order_date.str[:7]+'-01').groupby(['month_start','channel_id','category','warehouse_id']).net_revenue_paise.sum().rename('actual_revenue_paise').reset_index()
    target_detail=target_detail.merge(actual_detail,on=['month_start','channel_id','category','warehouse_id'],how='left').fillna({'actual_revenue_paise':0})
    target_detail['variance_paise']=target_detail.actual_revenue_paise-target_detail.target_revenue_paise
    target_detail['achievement']=target_detail.actual_revenue_paise/target_detail.target_revenue_paise
    for filename,frame in [('daily_sales',daily),('weekly_performance',weekly),('monthly_review',monthly),('inventory_ageing',inv),('stockout_risk',inv[inv.priority.eq('Critical')]),('category_performance',category),('target_vs_actual',target_detail),('data_quality_exceptions',pd.read_csv(p/'data_quality_exceptions.csv'))]:
        frame.to_csv(mis/f'{filename}.csv',index=False)
    # Source datasets for the Power BI package remain full, unaggregated, dimensionally modeled.
    pb=ROOT/'reports/powerbi/data';pb.mkdir(parents=True,exist_ok=True)
    for f in p.glob('*.csv'):
        if f.stem.startswith(('dim_','fact_')) or f.stem in ['inventory_analysis','customer_rfm','forecast_daily','forecast_scores','cohort_retention']:
            shutil.copyfile(f,pb/f.name)
    duration=round(time.perf_counter()-t,3)
    run=dict(seed=raw_manifest['seed'],rows=len(s),elapsed_seconds=duration,checks_passed=sum(c['passed'] for c in audit['checks']),exception_count=audit['exception_count'],mode='full rebuild' if regenerate else 'clean and analyse existing raw data',manual_workflow_benchmark='Not measured; no time-saved claim')
    write_json(p/'run_manifest.json',run);print(json.dumps(run,indent=2))
    return summary


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--reuse-raw',action='store_true');args=parser.parse_args()
    build(not args.reuse_raw)
