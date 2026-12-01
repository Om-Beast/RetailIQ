"""FastAPI analytics with parameterised PostgreSQL or lightweight SQLite reads.

Set DATABASE_URL for PostgreSQL. Without it, the deterministic demo SQLite file
is used. The hosted static demo uses the exact same exported accounting contract.
"""
from __future__ import annotations
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal
import json
import os
import sqlite3
import pandas as pd
from fastapi import FastAPI, Depends, Query, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from analytics.metrics import kpis,group_sales,inventory,customer_rfm,recommendations,targets
from pipelines.generate import CATEGORIES,START,END

ROOT=Path(__file__).resolve().parents[1]
app=FastAPI(title='RetailIQ Analytics API',version='1.0.0',description='Independent synthetic fashion retail portfolio. Amounts are integer INR paise. Returns are attributed to original orders, observed through 2026-11-30.')
app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:5173','http://127.0.0.1:5173'],allow_methods=['GET'],allow_headers=['Content-Type'])


def envelope(data,**metadata):
    if isinstance(data,pd.DataFrame):data=json.loads(data.to_json(orient='records',date_format='iso'))
    return {'data':data,'meta':{'currency':'INR','money_unit':'paise','extract_cutoff':str(END),'synthetic':True,**metadata}}


def parameters(start:date=START,end:date=END,channel:Annotated[int|None,Query(ge=1,le=4)]=None,category:str|None=None,warehouse:Annotated[int|None,Query(ge=1,le=3)]=None):
    if start>end:raise HTTPException(422,'start must be on or before end')
    if start<START or end>END:raise HTTPException(422,f'Available sales dates: {START} through {END}')
    if category is not None and category not in CATEGORIES:raise HTTPException(422,'Unknown product category')
    return dict(start=start,end=end,channel=channel,category=category,warehouse=warehouse)


def read_sales(filters=None):
    sql='''SELECT s.*,p.sku,p.product,p.category,p.size,p.color,p.supplier_id,c.region,c.acquired_date,h.channel,w.warehouse
           FROM fact_sales s JOIN dim_product p ON p.product_id=s.product_id
           JOIN dim_customer c ON c.customer_id=s.customer_id
           JOIN dim_channel h ON h.channel_id=s.channel_id JOIN dim_warehouse w ON w.warehouse_id=s.warehouse_id'''
    params=[];clauses=[]
    if filters:
        clauses=['s.order_date>=?','s.order_date<=?'];params=[str(filters['start']),str(filters['end'])]
        for col,key in [('s.channel_id','channel'),('p.category','category'),('s.warehouse_id','warehouse')]:
            if filters[key] is not None:clauses.append(col+'=?');params.append(filters[key])
    if clauses:sql+=' WHERE '+' AND '.join(clauses)
    url=os.environ.get('DATABASE_URL')
    if url:
        try:
            import psycopg
        except ImportError as e:raise HTTPException(503,'Install requirements.txt for the PostgreSQL driver') from e
        with psycopg.connect(url) as conn:
            with conn.cursor() as cur:
                cur.execute(sql.replace('?','%s'),params);frame=pd.DataFrame(cur.fetchall(),columns=[d.name for d in cur.description])
    else:
        db=Path(os.environ.get('RETAILIQ_DB_PATH',str(ROOT/'data/retailiq.sqlite')))
        if not db.exists():raise HTTPException(503,'Run python -m pipelines.build to create the analytical database')
        with sqlite3.connect(db) as conn:frame=pd.read_sql_query(sql,conn,params=params)
    for c in ['order_date','acquired_date']:frame[c]=frame[c].astype(str)
    return frame


@lru_cache(maxsize=1)
def all_sales():
    return read_sales()


@app.get('/api/health')
def health():
    s=all_sales();return envelope({'status':'ok','order_lines':len(s),'mode':'postgresql' if os.getenv('DATABASE_URL') else 'sqlite'})


@app.get('/api/kpis')
def executive(filters:dict=Depends(parameters)):
    s=read_sales(filters);k=kpis(s);t=targets(ROOT,**filters);k.update(target_revenue_paise=t,target_achievement=k['net_revenue_paise']/t if t else None)
    return envelope(k,scope={k:str(v) if isinstance(v,date) else v for k,v in filters.items()})


@app.get('/api/sales')
def sales(filters:dict=Depends(parameters),grain:Literal['day','week','month']='month'):
    s=read_sales(filters)
    if grain=='day':s['period']=s.order_date
    elif grain=='month':s['period']=s.order_date.str[:7]
    else:s['period']=pd.to_datetime(s.order_date).dt.to_period('W-SUN').dt.start_time.dt.strftime('%Y-%m-%d')
    return envelope(group_sales(s,['period']),grain=grain)


@app.get('/api/channels')
def channels(filters:dict=Depends(parameters)):
    return envelope(group_sales(read_sales(filters),['channel_id','channel']))


@app.get('/api/products')
def products(filters:dict=Depends(parameters),q:Annotated[str,Query(max_length=100)]='',page:Annotated[int,Query(ge=1)]=1,page_size:Annotated[int,Query(ge=1,le=100)]=20,sort:Literal['net_revenue_paise','gross_profit_paise','units','return_rate']='net_revenue_paise',direction:Literal['asc','desc']='desc'):
    frame=group_sales(read_sales(filters),['product_id','sku','product','category','size','color'])
    if q:frame=frame[frame.sku.str.contains(q,case=False,regex=False)|frame['product'].str.contains(q,case=False,regex=False)]
    frame=frame.sort_values(sort,ascending=direction=='asc');total=len(frame)
    return envelope(frame.iloc[(page-1)*page_size:page*page_size],page=page,page_size=page_size,total=total)


@app.get('/api/inventory')
def inventory_api(filters:dict=Depends(parameters),q:Annotated[str,Query(max_length=100)]='',page:Annotated[int,Query(ge=1)]=1,page_size:Annotated[int,Query(ge=1,le=100)]=20):
    v=inventory(ROOT,all_sales(),filters['end'],filters['warehouse'],filters['category'])
    if q:v=v[v.sku.str.contains(q,case=False,regex=False)]
    v=v.sort_values('suggested_reorder_qty',ascending=False);total=len(v)
    return envelope(v.iloc[(page-1)*page_size:page*page_size],page=page,total=total,channel_scope='All channels; shared inventory',snapshot=v.snapshot_date.max() if len(v) else None)


@app.get('/api/customers')
def customers(filters:dict=Depends(parameters),page:Annotated[int,Query(ge=1)]=1,page_size:Annotated[int,Query(ge=1,le=100)]=20):
    r=customer_rfm(read_sales(filters),filters['end']).sort_values('revenue_paise',ascending=False)
    segments=r.groupby('segment').agg(customers=('customer_id','size'),revenue_paise=('revenue_paise','sum')).reset_index()
    return envelope({'segments':json.loads(segments.to_json(orient='records')),'customers':json.loads(r.iloc[(page-1)*page_size:page*page_size].to_json(orient='records'))},page=page,total=len(r),value_basis='Historical selected-window revenue; not predictive CLV')


@app.get('/api/profitability')
def profitability(filters:dict=Depends(parameters)):
    k=kpis(read_sales(filters));return envelope(k,cost_assumptions='Fees and outbound shipping are not refunded. Only resalable returns recover COGS. Fixed overhead and tax excluded.')


@app.get('/api/forecasts')
def forecasts(category:str|None=None):
    if category is not None and category not in CATEGORIES:raise HTTPException(422,'Unknown category')
    f=pd.read_csv(ROOT/'data/processed/forecast_daily.csv');scores=pd.read_csv(ROOT/'data/processed/forecast_scores.csv')
    if category:f=f[f.category.eq(category)];scores=scores[scores.category.eq(category)]
    return envelope({'daily':json.loads(f.to_json(orient='records')),'evaluation':json.loads(scores.to_json(orient='records'))},scope='All channels and warehouses; fixed extract cutoff')


@app.get('/api/recommendations')
def decisions(filters:dict=Depends(parameters),page:Annotated[int,Query(ge=1)]=1,page_size:Annotated[int,Query(ge=1,le=100)]=20):
    s=read_sales(filters);inv=inventory(ROOT,all_sales(),filters['end'],filters['warehouse'],filters['category'])
    pro=group_sales(s,['product_id','sku','category']);ch=group_sales(s,['channel_id','channel'])
    r=recommendations(inv,pro,ch)
    return envelope(r[(page-1)*page_size:page*page_size],total=len(r),page=page,impact_basis='Cost exposure, not predicted savings')


@app.get('/api/data-quality')
def quality():
    p=ROOT/'data/processed';return envelope({'checks':json.loads((p/'summary.json').read_text())['validation_checks'],'exceptions':json.loads(pd.read_csv(p/'data_quality_exceptions.csv').to_json(orient='records'))},scope='Complete ETL run')


@app.get('/api/mis/{report_name}')
def report(report_name:Literal['daily_sales','weekly_performance','monthly_review','inventory_ageing','stockout_risk','category_performance','target_vs_actual','data_quality_exceptions'],format:Literal['csv','xlsx']='xlsx'):
    path=ROOT/'reports/mis'/f'{report_name}.{format}'
    if not path.exists():raise HTTPException(503,'Generate report workbooks using scripts/build_reports.py')
    return FileResponse(path,filename=path.name,media_type='text/csv' if format=='csv' else 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')


@app.get('/api/exports/excel')
def excel():
    path=ROOT/'reports/excel/RetailIQ_Business_Analytics.xlsx'
    if not path.exists():raise HTTPException(503,'Run the report builder first')
    return FileResponse(path,filename=path.name)
