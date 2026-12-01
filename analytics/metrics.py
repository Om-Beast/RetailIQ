"""Single accounting contract shared by reports, API and analytical exports."""
from __future__ import annotations
from pathlib import Path
from datetime import date, timedelta
import calendar
import numpy as np
import pandas as pd

MONEY = ['gross_sales_paise','discount_paise','net_sales_paise','refund_paise','net_revenue_paise','cogs_paise','gross_profit_paise','channel_fee_paise','shipping_paise','return_cost_paise','contribution_paise']


def ratio(n,d):
    return float(n/d) if d else None


def kpis(s:pd.DataFrame):
    out={c:int(s[c].sum()) for c in MONEY}
    fulfilled=s[s.fulfilled_qty>0]
    out.update(orders=int(fulfilled.order_id.nunique()),units_sold=int(s.fulfilled_qty.sum()),net_units=int(s.net_units.sum()),returned_units=int(s.returned_qty.sum()),customers=int(fulfilled.customer_id.nunique()),cancelled_lines=int(s.status.eq('cancelled').sum()),stockout_lines=int(s.status.eq('stockout').sum()))
    out.update(gross_margin=ratio(out['gross_profit_paise'],out['net_revenue_paise']),contribution_margin=ratio(out['contribution_paise'],out['net_revenue_paise']),return_rate=ratio(out['returned_units'],out['units_sold']),aov_paise=ratio(out['net_revenue_paise'],out['orders']))
    return out


def group_sales(s,by):
    frame=s.groupby(by,dropna=False).agg(net_revenue_paise=('net_revenue_paise','sum'),gross_sales_paise=('gross_sales_paise','sum'),discount_paise=('discount_paise','sum'),refund_paise=('refund_paise','sum'),cogs_paise=('cogs_paise','sum'),gross_profit_paise=('gross_profit_paise','sum'),contribution_paise=('contribution_paise','sum'),units=('fulfilled_qty','sum'),returned_units=('returned_qty','sum'),net_units=('net_units','sum'),lines=('line_id','size')).reset_index()
    order_counts=s[s.fulfilled_qty>0].groupby(by).order_id.nunique().rename('orders').reset_index()
    frame=frame.merge(order_counts,on=by,how='left').fillna(0)
    frame['gross_margin']=frame.gross_profit_paise.div(frame.net_revenue_paise.replace(0,np.nan))
    frame['contribution_margin']=frame.contribution_paise.div(frame.net_revenue_paise.replace(0,np.nan))
    frame['return_rate']=frame.returned_units.div(frame.units.replace(0,np.nan))
    return frame


def load_sales(root):
    p=root/'data/processed'
    s=pd.read_csv(p/'fact_sales.csv')
    for name,key,cols in [('dim_product','product_id',['sku','product','category','size','color','supplier_id']),('dim_customer','customer_id',['region','acquired_date']),('dim_channel','channel_id',['channel']),('dim_warehouse','warehouse_id',['warehouse'])]:
        d=pd.read_csv(p/f'{name}.csv')
        s=s.merge(d[[key]+cols],on=key,validate='many_to_one')
    return s


def filtered(s,start,end,channel=None,category=None,warehouse=None):
    mask=s.order_date.between(str(start),str(end))
    for key,value in [('channel_id',channel),('category',category),('warehouse_id',warehouse)]:
        if value is not None:mask &= s[key].eq(value)
    return s.loc[mask]


def targets(root,start,end,channel=None,category=None,warehouse=None):
    t=pd.read_csv(root/'data/processed/fact_sales_targets.csv')
    for key,val in [('channel_id',channel),('category',category),('warehouse_id',warehouse)]:
        if val is not None:t=t[t[key].eq(val)]
    total=0
    for r in t.itertuples():
        first=date.fromisoformat(r.month_start);last=first.replace(day=calendar.monthrange(first.year,first.month)[1])
        overlap=max(0,(min(last,end)-max(first,start)).days+1)
        total+=r.target_revenue_paise*overlap/last.day
    return round(total)


def customer_rfm(s,as_of):
    fulfilled=s[s.fulfilled_qty>0]
    r=fulfilled.groupby('customer_id').agg(last_order=('order_date','max'),orders=('order_id','nunique'),revenue_paise=('net_revenue_paise','sum'),first_order=('order_date','min')).reset_index()
    r['recency_days']=(pd.Timestamp(as_of)-pd.to_datetime(r.last_order)).dt.days
    r['r_score']=(6-np.ceil(r.recency_days.rank(pct=True,method='average')*5)).clip(1,5).astype(int)
    r['f_score']=np.ceil(r.orders.rank(pct=True,method='average')*5).clip(1,5).astype(int)
    r['m_score']=np.ceil(r.revenue_paise.rank(pct=True,method='average')*5).clip(1,5).astype(int)
    r['segment']=np.select([r.recency_days.le(45)&r.orders.ge(8),r.recency_days.le(120)&r.orders.ge(5),r.recency_days.gt(120)&r.orders.ge(3),r.orders.eq(1)&r.recency_days.le(60),r.recency_days.gt(240)],['Champions','Loyal','At risk','New','Hibernating'],default='Potential')
    return r


def inventory(root,s,as_of,warehouse=None,category=None,forecasts=None):
    p=root/'data/processed'
    snap=pd.read_csv(p/'fact_inventory_snapshot.csv')
    eligible=snap[snap.snapshot_date.le(str(as_of))]
    if eligible.empty:return pd.DataFrame()
    snap_date=eligible.snapshot_date.max()
    v=eligible[eligible.snapshot_date.eq(snap_date)].copy()
    products=pd.read_csv(p/'dim_product.csv');suppliers=pd.read_csv(p/'dim_supplier.csv');wh=pd.read_csv(p/'dim_warehouse.csv')
    v=v.merge(products,on='product_id',validate='many_to_one').merge(suppliers,on='supplier_id',validate='many_to_one').merge(wh[['warehouse_id','warehouse']],on='warehouse_id',validate='many_to_one')
    if warehouse is not None:v=v[v.warehouse_id.eq(warehouse)]
    if category is not None:v=v[v.category.eq(category)]
    cutoff=date.fromisoformat(snap_date);start=cutoff-timedelta(days=89)
    trailing=s[s.order_date.between(str(start),str(cutoff))]
    daily=trailing.groupby(['product_id','warehouse_id','order_date']).fulfilled_qty.sum().reset_index()
    demand=daily.groupby(['product_id','warehouse_id']).fulfilled_qty.agg(['sum',lambda x:float((x*x).sum())]).reset_index()
    demand.columns=['product_id','warehouse_id','demand_units_90','sum_squares']
    v=v.merge(demand,on=['product_id','warehouse_id'],how='left').fillna({'demand_units_90':0,'sum_squares':0})
    v['daily_demand']=v.demand_units_90/90
    # Missing sales days contribute zero; population variance uses all 90 calendar days.
    v['daily_std']=np.sqrt(np.maximum(0,v.sum_squares/90-v.daily_demand**2))
    v['safety_stock']=np.ceil(1.65*v.daily_std*np.sqrt(v.lead_time_days+7)).astype(int)
    v['reorder_point']=np.ceil(v.daily_demand*v.lead_time_days+v.safety_stock).astype(int)
    v['inventory_position']=v.on_hand_qty-v.reserved_qty+v.on_order_qty
    v['suggested_reorder_qty']=(np.ceil(np.maximum(0,v.daily_demand*(v.lead_time_days+7)+v.safety_stock-v.inventory_position)/v.moq)*v.moq).astype(int)
    v['days_of_cover']=v.on_hand_qty.div(v.daily_demand.replace(0,np.nan))
    v['weeks_of_cover']=v.days_of_cover/7
    v['aged_capital_paise']=(v.age_91_180+v.age_180_plus)*v.unit_cost_paise
    v['dead_stock_value_paise']=np.where(v.demand_units_90.eq(0),v.age_180_plus*v.unit_cost_paise,0)
    v['priority']=np.select([v.daily_demand.gt(0)&v.days_of_cover.lt(v.lead_time_days),v.on_hand_qty.eq(0)&v.daily_demand.gt(0),v.age_180_plus.gt(0)&v.days_of_cover.fillna(999).gt(180),v.suggested_reorder_qty.gt(0)],['Critical','Critical','Overstock','Review'],default='Healthy')
    return v


def recommendations(inv,products,channels):
    rows=[]
    for _,r in inv.iterrows():
        if r.priority=='Critical' and r.suggested_reorder_qty>0:
            rows.append(dict(id=f"stock-{r.product_id}-{r.warehouse_id}",priority="Critical",problem="Supply may run out before the next receipt",entity=r.sku,warehouse=r.warehouse,category=r.category,
                metric=f"{r.days_of_cover:.1f} days cover vs {r.lead_time_days} day lead time",action=f"Review inbound POs and order {r.suggested_reorder_qty} units (MOQ {r.moq})",impact_paise=None,assumptions="90 calendar days of observed fulfilled demand; lost sales censor demand; 95% normal service approximation; 7 day review cycle",source=f"fact_inventory_snapshot:{r.snapshot_date}; fact_sales:{r.product_id}/{r.warehouse_id}"))
        elif r.priority=='Overstock' and r.aged_capital_paise>0:
            rows.append(dict(id=f"age-{r.product_id}-{r.warehouse_id}",priority="High",problem="Capital tied up in ageing receipts",entity=r.sku,warehouse=r.warehouse,category=r.category,
                metric=f"{int(r.age_180_plus)} units older than 180 days",action="Pause replenishment; review transfer demand and controlled clearance",impact_paise=int(r.aged_capital_paise),assumptions="Impact is inventory cost exposed (>90 days), not expected cash recovery or savings",source=f"inventory_receipt_layers:{r.product_id}/{r.warehouse_id}"))
    for _,r in products[products.units.ge(100)&products.return_rate.gt(.24)].iterrows():
        rows.append(dict(id=f"return-{r.product_id}",priority="High",problem="High observed unit return rate",entity=r.sku,category=r.category,warehouse="All warehouses",metric=f"{r.return_rate:.1%} returns on {int(r.units)} shipped units",action="Inspect size guide, fit feedback and supplier quality before promotion",impact_paise=None,assumptions="At least 100 shipped units; recent orders have immature returns; association is not causation",source=f"fact_returns + fact_sales:product_id={r.product_id}"))
    for _,r in channels.iterrows():
        if r.contribution_margin<.12:
            rows.append(dict(id=f"channel-{r.channel_id}",priority="High",problem="Channel costs erode retained revenue",entity=r.channel,category="All categories",warehouse="All warehouses",metric=f"{r.contribution_margin:.1%} contribution margin",action="Review discount and fee terms before shifting incremental acquisition budget",impact_paise=None,assumptions="Contribution excludes fixed overhead and tax; contracted fees are not refunded on returns",source=f"fact_sales:channel_id={r.channel_id}"))
    for _,dest in inv[inv.priority.eq('Critical')].iterrows():
        candidates=inv[inv.product_id.eq(dest.product_id)&inv.warehouse_id.ne(dest.warehouse_id)&(inv.days_of_cover.gt(90)|inv.days_of_cover.isna())&inv.on_hand_qty.gt(12)].sort_values('on_hand_qty',ascending=False)
        if candidates.empty:continue
        src=candidates.iloc[0];spare=max(0,int(src.on_hand_qty-np.ceil(src.daily_demand*90)));qty=min(spare,int(np.ceil(dest.daily_demand*14)))
        if qty>0:rows.append(dict(id=f'transfer-{dest.product_id}-{dest.warehouse_id}',priority='High',problem='Stock imbalance across fulfilment centres',entity=dest.sku,category=dest.category,warehouse=dest.warehouse,metric=f'{dest.days_of_cover:.1f} destination days cover; {src.on_hand_qty} source units',action=f'Review {qty} unit transfer from {src.warehouse}',impact_paise=None,assumptions='Source retains 90 days of observed demand; destination receives up to 14 days. Transit cost/time, POs and commitments require review.',source=f'fact_inventory_snapshot:{dest.snapshot_date}; SKU {dest.product_id}; warehouses {src.warehouse_id}/{dest.warehouse_id}'))
    return sorted(rows,key=lambda x:(x['priority']!='Critical',-(x['impact_paise'] or 0),x['id']))
