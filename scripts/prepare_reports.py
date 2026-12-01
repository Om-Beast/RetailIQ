"""Prepare transparent JSON inputs for the Excel authoring runtime."""
from pathlib import Path
import json
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]


def prepare():
    p=ROOT/'data/processed';sales=pd.read_csv(p/'fact_sales.csv');channels=pd.read_csv(p/'dim_channel.csv')
    sales=sales.merge(channels[['channel_id','channel']],on='channel_id')
    source=sales.groupby(['order_date','channel']).agg(gross=('gross_sales_paise','sum'),discount=('discount_paise','sum'),refund=('refund_paise','sum'),cogs=('cogs_paise','sum'),fees=('channel_fee_paise','sum'),shipping=('shipping_paise','sum'),return_cost=('return_cost_paise','sum'),units=('fulfilled_qty','sum'),returned=('returned_qty','sum')).reset_index()
    oc=sales[sales.fulfilled_qty.gt(0)].groupby(['order_date','channel']).order_id.nunique().rename('orders').reset_index()
    source=source.merge(oc,on=['order_date','channel'],how='left').fillna(0)
    sales['month_start']=sales.order_date.str[:7]+'-01'
    actual=sales.groupby(['month_start','channel_id']).net_revenue_paise.sum().rename('actual').reset_index()
    targets=pd.read_csv(p/'fact_sales_targets.csv').groupby(['month_start','channel_id']).target_revenue_paise.sum().rename('target').reset_index()
    monthly=targets.merge(actual,on=['month_start','channel_id'],how='left').merge(channels[['channel_id','channel']],on='channel_id').fillna(0)
    products=pd.read_csv(p/'product_analysis.csv');inv=pd.read_csv(p/'inventory_analysis.csv');dims=pd.read_csv(p/'dim_product.csv')
    invcols=['sku','warehouse','on_hand_qty','on_order_qty','unit_cost_paise','age_0_30','age_31_60','age_61_90','age_91_180','age_180_plus','demand_units_90','sum_squares','lead_time_days','moq']
    sourcecols=['order_date','channel','gross','discount','refund','cogs','fees','shipping','return_cost','units','returned','orders']
    for c in ['gross','discount','refund','cogs','fees','shipping','return_cost']:source[c]/=100
    for c in ['actual','target']:monthly[c]/=100
    for c in ['net_revenue_paise','gross_profit_paise','contribution_paise']:products[c]/=100
    inv['unit_cost_paise']/=100
    payload=dict(source=json.loads(source[sourcecols].to_json(orient='values')),monthly=json.loads(monthly[['month_start','channel','actual','target']].to_json(orient='values')),
        products=json.loads(products[['sku','product','category','size','color','net_revenue_paise','gross_profit_paise','contribution_paise','units','returned_units','orders']].to_json(orient='values')),
        inventory=json.loads(inv[invcols].to_json(orient='values')),product_source=json.loads(dims[['sku','category','size','color','supplier_id']].to_json(orient='values')),
        checks=json.loads(pd.read_csv(p/'validation_checks.csv').to_json(orient='records')),exceptions=json.loads(pd.read_csv(p/'data_quality_exceptions.csv').to_json(orient='values')),
        expected=json.loads((p/'summary.json').read_text()),mis={})
    for csv in sorted((ROOT/'reports/mis').glob('*.csv')):
        frame=pd.read_csv(csv,low_memory=False)
        if csv.stem in ['inventory_ageing','stockout_risk']:
            frame=frame[['sku','warehouse','on_hand_qty','on_order_qty','inventory_value_paise','age_0_30','age_31_60','age_61_90','age_91_180','age_180_plus','aged_capital_paise','daily_demand','lead_time_days','suggested_reorder_qty','priority']]
        payload['mis'][csv.stem]={'columns':frame.columns.tolist(),'rows':json.loads(frame.to_json(orient='values'))}
    out=ROOT/'data/report_inputs.json';out.write_text(json.dumps(payload,separators=(',',':')))
    return out


if __name__=='__main__':print(prepare())
