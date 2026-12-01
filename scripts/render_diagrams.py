"""Render precise Graphviz diagrams; Mermaid sources are supplied alongside."""
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[1]


def render():
    out=ROOT/'docs/architecture';out.mkdir(parents=True,exist_ok=True)
    base='''digraph G { graph [rankdir=TB,bgcolor="white",pad=.35,nodesep=.35,ranksep=.65,fontname="Arial",splines=polyline]; node [shape=box,style="rounded,filled",fillcolor="#f1f5f9",color="#d5dfe9",fontname="Arial",fontsize=12,margin=".18,.12",fontcolor="#203e61"]; edge [color="#91a7bc",arrowsize=.65,penwidth=1.1,fontname="Arial",fontsize=10];'''
    diagrams={
        'architecture':base+'''
            raw [label="Seeded simulation\nRaw exports + trusted ledgers"];
            etl [label="Audited ETL\n268 controlled exceptions · 15 controls",fillcolor="#e8f4ef"];
            model [label="Clean facts and dimensions\nInteger paise · explicit table grains"];
            db [label="PostgreSQL SQL analyses\n32 executed business questions"];
            api [label="FastAPI + SQLite demo\nValidated, parameterised reads"];
            web [label="React / TypeScript workspace\nCompact extract · live filtering"];
            reports [label="Excel / MIS / Power BI assets\nShared metric definitions"];
            decisions [label="Business decisions\nInventory · margin · retention"];
            raw -> etl -> model;
            model -> db; model -> api; model -> web; model -> reports;
            {rank=same;db;api;web;reports;}
            db -> decisions; web -> decisions; reports -> decisions;
        }''',
        'star-schema':base+'''
            sales [label="fact_sales\nOne attempted order line",fillcolor="#e5f1ed"];
            product [label="dim_product\nOne SKU"];
            customer [label="dim_customer\nOne customer"];
            date [label="dim_date\nOne calendar day"];
            channel [label="dim_channel\nOne channel"];
            warehouse [label="dim_warehouse\nOne fulfilment centre"];
            promotion [label="dim_promotion\nOne promotion rule"];
            supplier [label="dim_supplier\nOne supplier"];
            stock [label="fact_inventory_snapshot\nSKU / warehouse / sampled date"];
            ret [label="fact_returns\nOne partial return event"];
            moves [label="fact_inventory_movements\nOne signed receipt allocation"];
            po [label="fact_purchase_orders\nOne SKU / warehouse PO"];
            targets [label="fact_sales_targets\nMonth / channel / category / warehouse"];
            {rank=same;product;customer;date;channel;}
            product -> sales; customer -> sales; date -> sales; channel -> sales;
            promotion -> sales; warehouse -> sales;
            sales -> stock [style=invis];
            product -> stock; product -> ret; product -> moves; product -> po;
            warehouse -> stock; warehouse -> moves; warehouse -> po; warehouse -> targets;
            channel -> targets; supplier -> product; supplier -> po;
            {rank=same;stock;ret;moves;}
            {rank=same;po;targets;}
        }''',
        'er-diagram':base+'''
            node [shape=record,style=filled];
            product [label="{dim_product|PK product_id|UNIQUE sku|category · size · color|FK supplier_id}"];
            customer [label="{dim_customer|PK customer_id|region · acquired_date}"];
            date [label="{dim_date|PK date_key|month_start · week_start}"];
            channel [label="{dim_channel|PK channel_id|fee_rate · shipping_paise}"];
            warehouse [label="{dim_warehouse|PK warehouse_id|warehouse · region}"];
            supplier [label="{dim_supplier|PK supplier_id|lead_time_days · moq}"];
            promotion [label="{dim_promotion|PK promotion_id|promotion}"];
            sales [label="{fact_sales|PK line_id|FK order_date · product_id|FK customer_id · channel_id|FK warehouse_id · promotion_id|order_id · fulfilled_qty|gross / discount / refund paise|net revenue / COGS / contribution}",fillcolor="#e5f1ed"];
            returns [label="{fact_returns|PK return_id|FK line_id · product_id|FK channel_id · warehouse_id|returned_qty · resalable_qty|refund / recovered COGS paise}"];
            snapshot [label="{fact_inventory_snapshot|PK snapshot_date + product_id + warehouse_id|on_hand_qty · on_order_qty|five receipt-age quantity buckets}"];
            movements [label="{fact_inventory_movements|PK movement_id|FK product_id · warehouse_id|movement_date · signed quantity|original_receipt_date · reference_id}"];
            po [label="{fact_purchase_orders|PK po_id|FK product_id · warehouse_id · supplier_id|ordered / expected / receipt dates|ordered_qty · received_qty}"];
            targets [label="{fact_sales_targets|PK month + channel + category + warehouse|target_revenue_paise · target_margin}"];
            layers [label="{inventory_receipt_layers|PK layer_id|FK product_id · warehouse_id|original_receipt_date|remaining_qty · unit_cost_paise}"];
            {rank=same;customer;date;channel;promotion;}
            supplier -> product; product -> sales; customer -> sales; date -> sales; channel -> sales; promotion -> sales; warehouse -> sales;
            sales -> returns [label="line_id"];
            product -> returns; channel -> returns; warehouse -> returns;
            product -> snapshot; warehouse -> snapshot;
            product -> movements; warehouse -> movements;
            product -> po; supplier -> po; warehouse -> po;
            channel -> targets; warehouse -> targets;
            product -> layers; warehouse -> layers;
            {rank=same;snapshot;movements;returns;}
            {rank=same;po;targets;layers;}
        }'''
    }
    for name,source in diagrams.items():
        dot=out/f'{name}.dot';dot.write_text(source)
        subprocess.run(['dot','-Tsvg',str(dot),'-o',str(out/f'{name}.svg')],check=True)


if __name__=='__main__':render()
