"""Meaningful accounting, inventory, forecast and API regression checks.

Run from the root: python -m unittest discover -s tests -v
"""
from pathlib import Path
from datetime import date
import json
import math
import unittest
import zipfile
import numpy as np
import pandas as pd
from fastapi.testclient import TestClient
from analytics.metrics import kpis,load_sales,inventory
from analytics.forecast import seasonal_naive,evaluate,forecast_categories
from pipelines.generate import fifo_take,START,END
from backend.app import app

ROOT=Path(__file__).resolve().parents[1]


class RetailIQTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=ROOT/'data/processed';cls.s=load_sales(ROOT);cls.summary=json.loads((cls.p/'summary.json').read_text());cls.client=TestClient(app)

    def test_01_dataset_scale_and_grains(self):
        manifest=json.loads((ROOT/'data/raw/generation_manifest.json').read_text())
        self.assertEqual(manifest['seed'],42727);self.assertGreaterEqual(len(self.s),100000)
        self.assertEqual(len(self.s),self.s.line_id.nunique());self.assertGreaterEqual(self.s.product_id.nunique(),1000)
        self.assertEqual(len(pd.read_csv(self.p/'dim_product.csv')),1280)
        self.assertEqual(len(pd.read_csv(self.p/'product_analysis.csv')),1280)
        self.assertEqual(len(pd.read_csv(self.p/'dim_customer.csv')),12000)
        self.assertEqual(self.s.order_date.min(),str(START));self.assertEqual(self.s.order_date.max(),str(END))

    def test_02_clean_sales_recover_trusted_source(self):
        trusted=pd.read_csv(ROOT/'data/raw/operational_sales_ledger.csv').sort_values('line_id').reset_index(drop=True)
        actual=pd.read_csv(self.p/'fact_sales.csv').sort_values('line_id').reset_index(drop=True)
        pd.testing.assert_frame_equal(actual[trusted.columns],trusted,check_dtype=False)
        log=pd.read_csv(self.p/'data_quality_exceptions.csv');self.assertEqual(len(log),268)
        self.assertEqual(log.rule.eq('Duplicate line ID').sum(),40)
        self.assertEqual(log.rule.eq('Return exceeds fulfilled quantity').sum(),12)

    def test_03_gross_to_contribution_integer_bridge(self):
        s=self.s
        self.assertEqual(int(s.net_revenue_paise.sum()),int(s.gross_sales_paise.sum()-s.discount_paise.sum()-s.refund_paise.sum()))
        self.assertEqual(int(s.contribution_paise.sum()),int(s.net_revenue_paise.sum()-s.cogs_paise.sum()-s.channel_fee_paise.sum()-s.shipping_paise.sum()-s.return_cost_paise.sum()))

    def test_04_partial_and_damaged_returns(self):
        s=self.s
        self.assertTrue(((s.returned_qty>0)&(s.returned_qty<s.fulfilled_qty)).any())
        damaged=s[(s.returned_qty>0)&s.resalable_qty.eq(0)]
        self.assertGreater(len(damaged),0)
        self.assertTrue((damaged.cogs_paise==damaged.fulfilled_qty*damaged.unit_cost_paise).all())
        self.assertTrue((s.returned_qty<=s.fulfilled_qty).all())

    def test_05_orders_are_distinct_across_product_grains(self):
        s=self.s[self.s.fulfilled_qty.gt(0)]
        true=s.order_id.nunique();sum_categories=s.groupby('category').order_id.nunique().sum()
        self.assertGreater(sum_categories,true);self.assertEqual(kpis(self.s)['orders'],true)

    def test_06_fifo_oldest_layers_are_consumed_first(self):
        layers=[(-220,4),(-35,6),(0,5)]
        allocation=fifo_take(layers,7)
        self.assertEqual(allocation,[(-220,4),(-35,3)]);self.assertEqual(layers,[(-35,3),(0,5)])
        with self.assertRaises(ValueError):fifo_take(layers,9)

    def test_07_stock_movement_and_snapshot_reconcile_every_position(self):
        m=pd.read_csv(self.p/'fact_inventory_movements.csv',low_memory=False).groupby(['product_id','warehouse_id']).quantity.sum()
        sn=pd.read_csv(self.p/'fact_inventory_snapshot.csv');latest=sn[sn.snapshot_date.eq(str(END))].set_index(['product_id','warehouse_id'])
        self.assertEqual(float(latest.on_hand_qty.sub(m,fill_value=0).abs().sum()),0)
        self.assertTrue((sn.on_hand_qty==sn[['age_0_30','age_31_60','age_61_90','age_91_180','age_180_plus']].sum(axis=1)).all())

    def test_08_fifo_capital_matches_original_receipts(self):
        l=pd.read_csv(self.p/'inventory_receipt_layers.csv');age=(pd.Timestamp(END)-pd.to_datetime(l.original_receipt_date)).dt.days
        value=int((l.loc[age>90,'remaining_qty']*l.loc[age>90,'unit_cost_paise']).sum())
        self.assertEqual(value,self.summary['inventory']['aged_capital_paise'])

    def test_09_reorder_uses_zero_sales_days_and_open_pos(self):
        v=inventory(ROOT,self.s,END);r=v[v.daily_demand.gt(0)].iloc[31]
        subset=self.s[self.s.product_id.eq(r.product_id)&self.s.warehouse_id.eq(r.warehouse_id)&self.s.order_date.between('2026-09-02','2026-11-30')]
        day=subset.groupby('order_date').fulfilled_qty.sum().reindex(pd.date_range('2026-09-02',END).strftime('%Y-%m-%d'),fill_value=0)
        mean=day.sum()/90;std=day.std(ddof=0);safety=math.ceil(1.65*std*math.sqrt(r.lead_time_days+7))
        reorder=math.ceil(max(0,mean*(r.lead_time_days+7)+safety-r.on_hand_qty-r.on_order_qty)/r.moq)*r.moq
        self.assertAlmostEqual(r.daily_demand,mean);self.assertEqual(r.safety_stock,safety);self.assertEqual(r.suggested_reorder_qty,reorder)

    def test_10_historical_inventory_uses_latest_available_snapshot(self):
        v=inventory(ROOT,self.s,date(2026,10,12));self.assertEqual(set(v.snapshot_date),{'2026-09-30'})

    def test_11_forecast_metrics_and_intermittent_baseline(self):
        self.assertEqual(evaluate(np.array([0.,0.]),np.array([1.,0.]))['wape'],None)
        self.assertAlmostEqual(evaluate(np.array([10.,20.]),np.array([8.,24.]))['mae'],3)
        self.assertAlmostEqual(evaluate(np.array([10.,20.]),np.array([8.,24.]))['wape'],.2)
        np.testing.assert_array_equal(seasonal_naive(np.array([0.,1.,0.,2.,0.,3.,0.]),10),[0,1,0,2,0,3,0,0,1,0])

    def test_12_forecast_model_selection_never_uses_final_test(self):
        s=self.s[self.s.category.eq('Accessories')].copy()
        _,a=forecast_categories(s,str(START),str(END))
        s.loc[s.order_date.ge('2026-10-06'),'fulfilled_qty']*=7
        _,b=forecast_categories(s,str(START),str(END))
        self.assertEqual(a[a.selected].model.tolist(),b[b.selected].model.tolist())
        self.assertEqual(a.train_end.unique().tolist(),['2026-10-05']);self.assertEqual(a.test_days.unique().tolist(),[56])

    def test_13_forecast_future_has_no_fabricated_actuals(self):
        f=pd.read_csv(self.p/'forecast_daily.csv');future=f[f.kind.eq('Future')]
        self.assertTrue(future.actual.isna().all());self.assertEqual(len(future),8*30);self.assertTrue(future.forecast.ge(0).all())
        self.assertEqual(future.date.min(),'2026-12-01')

    def test_14_api_health_and_kpi_consistency(self):
        self.assertEqual(self.client.get('/api/health').status_code,200)
        r=self.client.get('/api/kpis').json()['data'];self.assertEqual(r['net_revenue_paise'],self.summary['kpis']['net_revenue_paise'])

    def test_15_api_combined_filters_and_pagination(self):
        q=dict(start='2026-09-01',end='2026-11-30',channel=2,category='Jeans',warehouse=1)
        r=self.client.get('/api/kpis',params=q);self.assertEqual(r.status_code,200)
        s=self.s[self.s.order_date.between(q['start'],q['end'])&self.s.channel_id.eq(2)&self.s.category.eq('Jeans')&self.s.warehouse_id.eq(1)]
        self.assertEqual(r.json()['data']['net_revenue_paise'],int(s.net_revenue_paise.sum()))
        p=self.client.get('/api/products',params={**q,'page_size':3,'page':2}).json();self.assertEqual(len(p['data']),3);self.assertGreater(p['meta']['total'],3)

    def test_16_api_rejects_invalid_and_injection_inputs(self):
        for params in [dict(start='2026-11-30',end='2026-01-01'),dict(channel=99),dict(category="Jeans'; DROP TABLE fact_sales;--"),dict(start='bad')]:
            self.assertEqual(self.client.get('/api/kpis',params=params).status_code,422)
        self.assertEqual(self.client.get('/api/products',params={'q':"' OR 1=1 --"}).json()['data'],[])
        self.assertEqual(self.client.get('/api/products',params={'sort':'drop table'}).status_code,422)

    def test_17_api_forecasts_and_quality(self):
        r=self.client.get('/api/forecasts',params={'category':'Jeans'}).json()['data'];self.assertEqual(len(r['daily']),86)
        q=self.client.get('/api/data-quality').json()['data'];self.assertEqual(len(q['exceptions']),268);self.assertTrue(all(c['passed'] for c in q['checks']))

    def test_18_excel_file_and_api_export(self):
        book=ROOT/'reports/excel/RetailIQ_Business_Analytics.xlsx'
        self.assertTrue(book.exists(),'Generate the Excel workbooks before running the complete suite')
        with zipfile.ZipFile(book) as z:
            self.assertIsNone(z.testzip());xml=z.read('xl/workbook.xml').decode();self.assertIn('Executive Summary',xml);self.assertIn('Inventory Ageing',xml)
            formula_xml=''.join(z.read(n).decode() for n in z.namelist() if n.startswith('xl/worksheets/sheet') and n.endswith('.xml'))
            self.assertIn('SUMIFS',formula_xml);self.assertIn('XLOOKUP',formula_xml);self.assertIn('COUNTIFS',formula_xml)
            self.assertNotIn('t="e"',formula_xml,'Unexpected cached formula error in saved workbook')
        response=self.client.get('/api/exports/excel');self.assertEqual(response.status_code,200);self.assertTrue(response.content.startswith(b'PK'))

    def test_19_all_mis_reports_are_downloadable(self):
        names=['daily_sales','weekly_performance','monthly_review','inventory_ageing','stockout_risk','category_performance','target_vs_actual','data_quality_exceptions']
        for n in names:
            for fmt in ['csv','xlsx']:
                response=self.client.get('/api/mis/'+n,params={'format':fmt});self.assertEqual(response.status_code,200,(n,fmt))
        self.assertEqual(self.client.get('/api/mis/../../.env').status_code,404)

    def test_20_exported_static_contract_reconciles(self):
        public=ROOT/'frontend/public/data';rows=json.loads((public/'sales.json').read_text())['rows']
        revenue=sum(r[8]-r[9]-r[10] for r in rows);contribution=sum(r[8]-r[9]-r[10]-r[11]-r[12]-r[13]-r[14] for r in rows)
        self.assertEqual(revenue,self.summary['kpis']['net_revenue_paise']);self.assertEqual(contribution,self.summary['kpis']['contribution_paise'])

    def test_21_recommendations_expose_evidence_and_assumptions(self):
        response=self.client.get('/api/recommendations',params={'page_size':10})
        self.assertEqual(response.status_code,200);data=response.json()['data'];self.assertGreater(len(data),0)
        for r in data:
            self.assertTrue(all(r.get(k) for k in ['problem','metric','entity','priority','action','assumptions','source']))
            self.assertIn('impact_paise',r)

    def test_22_powerbi_package_reconciles_source_and_target_grains(self):
        folder=ROOT/'reports/powerbi';json.loads((folder/'theme.json').read_text())
        s=pd.read_csv(folder/'data/fact_sales.csv')
        self.assertEqual(int(s.net_revenue_paise.sum()),self.summary['kpis']['net_revenue_paise'])
        targets=pd.read_csv(folder/'data/fact_sales_targets.csv')
        self.assertFalse(targets.duplicated(['month_start','channel_id','category','warehouse_id']).any())
        self.assertGreaterEqual((folder/'measures.dax').read_text().count(' = '),35)


if __name__=='__main__':unittest.main(verbosity=2)
