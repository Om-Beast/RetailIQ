"""A stock-constrained, deterministic retail simulation. No downloaded business data.

Receipt layers retain their original receipt date through resalable returns.
Money is paise (1 INR = 100 paise). Opening stock is recorded as a movement.
"""
from __future__ import annotations

from bisect import insort
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
import json
import numpy as np
import pandas as pd

SEED = 42727
START = date(2024, 12, 1)
END = date(2026, 11, 30)
CATEGORIES = ["T-shirts", "Shirts", "Jeans", "Cargo Pants", "Hoodies", "Jackets", "Oversized Clothing", "Accessories"]
REGIONS = ["North", "South", "East", "West"]


def fifo_take(layers: list, quantity: int) -> list:
    """Consume oldest received units, returning (original_date, qty) allocations."""
    if sum(x[1] for x in layers) < quantity:
        raise ValueError("FIFO cannot issue more units than are available")
    allocations = []
    while quantity:
        received, available = layers[0]
        used = min(available, quantity)
        allocations.append((received, used))
        quantity -= used
        if available == used:
            layers.pop(0)
        else:
            layers[0] = (received, available - used)
    return allocations


def generate(root: Path, seed: int = SEED, orders_count: int = 92000) -> dict:
    rng = np.random.default_rng(seed)
    raw = root / "data/raw"
    raw.mkdir(parents=True, exist_ok=True)
    days = (END - START).days + 1
    dates = [START + timedelta(days=i) for i in range(days)]
    suppliers = pd.DataFrame([dict(supplier_id=i+1, supplier=f"Supplier {i+1:02}", lead_time_days=int(rng.integers(9, 26)), moq=12) for i in range(16)])
    channels = pd.DataFrame([
        dict(channel_id=1, channel="DTC Website", fee_rate=.025, shipping_paise=5900, base_return_rate=.08),
        dict(channel_id=2, channel="Fashion Marketplace", fee_rate=.24, shipping_paise=7900, base_return_rate=.21),
        dict(channel_id=3, channel="Retail Stores", fee_rate=.035, shipping_paise=1200, base_return_rate=.045),
        dict(channel_id=4, channel="Value Marketplace", fee_rate=.29, shipping_paise=6500, base_return_rate=.17),
    ])
    warehouses = pd.DataFrame([dict(warehouse_id=i+1, warehouse=n, region=r) for i,(n,r) in enumerate([("Delhi FC","North"),("Bengaluru FC","South"),("Mumbai FC","West")])])
    products = []
    for cat_id, category in enumerate(CATEGORIES):
        for style in range(8):
            price = [799,1199,1799,1599,1999,2999,999,499][cat_id] + style*50
            slow = style == 7 and cat_id in [2, 4, 5, 7]
            launch_day = int(rng.choice([0,0,0,0,0,90,210,390])) if style == 6 else 0
            for size_index, size in enumerate(["XS","S","M","L","XL"]):
                for color_index, color in enumerate(["Black","Navy","Olive","Ivory"]):
                    pid = len(products)+1
                    products.append(dict(product_id=pid, sku=f"RQ-{cat_id+1:02}{style+1:02}-{size}-{color[:2].upper()}",
                        product=f"{['Everyday','Oxford','Straight','Utility','Essential','Alpine','Relaxed','Studio'][cat_id]} {category} {style+1:02}",
                        category=category, size=size, color=color, style_id=cat_id*8+style+1, supplier_id=cat_id*2+style%2+1,
                        launch_date=str(START+timedelta(days=launch_day)), list_price_paise=price*100,
                        unit_cost_paise=int(price*rng.uniform(.34,.46))*100,
                        demand_weight=float([.10,.22,.30,.26,.12][size_index]*[1.5,1.1,.8,.7][color_index]*(.07 if slow else 1)*rng.uniform(.65,1.45)),
                        simulation_pattern="slow" if slow else ("supply_delay" if style==0 and cat_id in [0,6] else "normal")))
    product = pd.DataFrame(products)
    nsku = len(product)
    launch = [(date.fromisoformat(x)-START).days for x in product.launch_date]
    customers = pd.DataFrame(dict(customer_id=np.arange(1,12001), customer=[f"Customer {i:05}" for i in range(1,12001)], region=rng.choice(REGIONS,12000,p=[.29,.28,.16,.27])))
    customer_weights = rng.pareto(2.6,12000)+.4
    customer_weights /= customer_weights.sum()
    calendar_weights = np.array([(0.75+.5*i/days)*(1.23 if d.weekday()>=5 else 1)*(1.45 if d.month in [10,11] else 1) for i,d in enumerate(dates)])
    calendar_weights /= calendar_weights.sum()
    order_day = rng.choice(days,orders_count,p=calendar_weights)
    order_customer = rng.choice(12000,orders_count,p=customer_weights)
    order_channel = rng.choice(4,orders_count,p=[.36,.34,.20,.10])
    # An explicit late-period marketplace mix change, documented as a simulation.
    late = (order_day > 540) & (rng.random(orders_count)<.14)
    order_channel[late] = 1
    line_counts = 1+(rng.random(orders_count)<.55).astype(int)+(rng.random(orders_count)<.14).astype(int)
    order_idx = np.repeat(np.arange(orders_count),line_counts)
    line_day = order_day[order_idx]
    line_customer = order_customer[order_idx]
    line_channel = order_channel[order_idx]
    line_region = customers.region.to_numpy()[line_customer]
    nlines = len(order_idx)
    selected = np.zeros(nlines,dtype=int)
    month_key = np.array([str(d)[:7] for d in dates])[line_day]
    category_arr = product.category.to_numpy()
    for month in sorted(set(month_key)):
        month_start = date.fromisoformat(month+"-01")
        month_number = month_start.month
        winter = month_number in [11,12,1,2]
        for region in REGIONS:
            mask = (month_key==month)&(line_region==region)
            weights = product.demand_weight.to_numpy().copy()
            weights[np.array([date.fromisoformat(x)>month_start for x in product.launch_date])] = 0
            weights *= np.where(np.isin(category_arr,["Hoodies","Jackets"]), (2.8 if winter else .34)*(1.3 if region=="North" else .8), 1)
            weights *= np.where(category_arr=="Oversized Clothing",1.5 if region in ["South","West"] else 1,1)
            weights *= np.where(np.isin(category_arr,["T-shirts","Shirts"]),1.3 if month_number in [3,4,5,6] else 1,1)
            selected[mask] = rng.choice(nsku,int(mask.sum()),p=weights/weights.sum())
    quantities = rng.choice([1,2,3],nlines,p=[.87,.12,.01])
    random_cancel = rng.random(nlines)<.025
    sales = []
    movements = []
    purchase_orders = []
    returns = []
    snapshots = []
    layers = defaultdict(list)
    stock = np.zeros((nsku,3),dtype=int)
    on_order = np.zeros_like(stock)
    arrivals = defaultdict(list)
    return_events = defaultdict(list)
    sales_events = defaultdict(list)
    for i in np.argsort(line_day,kind="stable"):
        sales_events[int(line_day[i])].append(int(i))
    # Ex-ante simulation rates guide procurement. Analytical demand is separately computed from observed sales.
    expected = np.bincount(selected,weights=quantities,minlength=nsku)/days/3
    lead_times = suppliers.set_index("supplier_id").lead_time_days.to_dict()
    def movement(pid,wh,day,kind,qty,received,reference):
        movements.append(dict(movement_id=len(movements)+1, product_id=pid+1, warehouse_id=wh+1, movement_date=str(START+timedelta(days=day)),
            movement_type=kind, quantity=int(qty), original_receipt_date=str(START+timedelta(days=received)), reference_id=reference))
    for pid,p in enumerate(products):
        if launch[pid]>0:
            continue
        for wh in range(3):
            qty = int(rng.integers(38,65) if p['simulation_pattern']=="slow" else max(6,expected[pid]*35+rng.integers(3,9)))
            age = int(rng.integers(210,360) if p['simulation_pattern']=="slow" else rng.integers(1,45))
            layers[(pid,wh)] = [(-age,qty)]
            stock[pid,wh] += qty
            movement(pid,wh,0,"opening",qty,-age,"OPEN")
    for day,d in enumerate(dates):
        for pid,wh,qty,po_index in arrivals.pop(day,[]):
            stock[pid,wh] += qty
            on_order[pid,wh] -= qty
            insort(layers[(pid,wh)],(day,qty))
            purchase_orders[po_index]['received_qty'] = qty
            purchase_orders[po_index]['status'] = "received"
            movement(pid,wh,day,"receipt",qty,day,purchase_orders[po_index]['po_id'])
        for record,pid,wh,allocation in return_events.pop(day,[]):
            returns.append(record)
            if record['resalable_qty']:
                remaining=record['resalable_qty']
                for received,issued in allocation:
                    q=min(remaining,issued)
                    if q:
                        insort(layers[(pid,wh)],(received,q))
                        stock[pid,wh]+=q
                        movement(pid,wh,day,"return_in",q,received,record['return_id'])
                        remaining-=q
        for i in sales_events[day]:
            pid=int(selected[i]); ch=int(line_channel[i]); customer=int(line_customer[i]); region=line_region[i]
            wh={"North":0,"East":0,"South":1,"West":2}[region]
            p=products[pid]; quantity=int(quantities[i])
            status="cancelled" if random_cancel[i] else ("fulfilled" if stock[pid,wh]>=quantity else "stockout")
            promotion = 1
            discount = [0.08,.22,.05,.30][ch]
            if d.month in [10,11]:
                discount += .12; promotion=2
            elif d.weekday()>=5:
                discount += .05; promotion=3
            if day>540 and ch in [1,3]:
                discount+=.08; promotion=4
            discount=min(discount,.60)
            price=p['list_price_paise']
            gross=price*quantity if status=="fulfilled" else 0
            disc=int(round(gross*discount))
            net_sales=gross-disc
            row=dict(line_id=i+1, order_id=int(order_idx[i])+1, order_date=str(d),product_id=pid+1,customer_id=customer+1,channel_id=ch+1,warehouse_id=wh+1,promotion_id=promotion,
                status=status,ordered_qty=quantity,fulfilled_qty=quantity if status=="fulfilled" else 0,unit_price_paise=price,unit_cost_paise=p['unit_cost_paise'],
                discount_rate=round(discount,4),gross_sales_paise=gross,discount_paise=disc,net_sales_paise=net_sales,
                channel_fee_paise=int(round(net_sales*channels.iloc[ch].fee_rate)),shipping_paise=int(channels.iloc[ch].shipping_paise) if status=="fulfilled" else 0)
            sales.append(row)
            if status!="fulfilled":
                continue
            allocation=fifo_take(layers[(pid,wh)],quantity)
            stock[pid,wh]-=quantity
            for received,q in allocation:
                movement(pid,wh,day,"sale",-q,received,row['line_id'])
            return_prob=float(channels.iloc[ch].base_return_rate)+(0.07 if p['category'] in ["Jeans","Shirts"] else 0)+(.03 if p['size'] in ["XS","XL"] else 0)
            if rng.random()<return_prob:
                return_day=day+int(rng.integers(4,26))
                returned=int(rng.integers(1,quantity+1))
                resalable=returned if rng.random()<.78 else 0
                refund=int(round(net_sales*returned/quantity))
                # Return IDs derive from the unique line ID; one partial return event per line.
                r=dict(return_id=row['line_id'],line_id=row['line_id'],product_id=pid+1,channel_id=ch+1,warehouse_id=wh+1,order_date=str(d),return_date=str(START+timedelta(days=return_day)),returned_qty=returned,resalable_qty=resalable,
                    refund_paise=refund,recovered_cogs_paise=resalable*p['unit_cost_paise'],return_cost_paise=4500+returned*900,
                    reason=str(rng.choice(["Size / fit","Changed mind","Quality issue","Wrong item"],p=[.55,.26,.14,.05])))
                if return_day<days:
                    return_events[return_day].append((r,pid,wh,allocation))
        # Periodic review with a 7-day cycle; delayed suppliers create real lost sales.
        if day%7==0:
            for pid,p in enumerate(products):
                if launch[pid]>day or p['simulation_pattern']=="slow":
                    continue
                lead=lead_times[p['supplier_id']]
                for wh in range(3):
                    rate=expected[pid]*[1.25,.88,.90][wh]
                    threshold=max(3,int(np.ceil(rate*(lead+7)+2)))
                    if stock[pid,wh]+on_order[pid,wh]>=threshold:
                        continue
                    qty=int(max(12,np.ceil((threshold+rate*21-stock[pid,wh]-on_order[pid,wh])/12)*12))
                    delay=int(rng.integers(8,23)) if p['simulation_pattern']=="supply_delay" and day>500 else int(rng.integers(-2,5))
                    actual_lead=max(3,lead+delay)
                    po=dict(po_id=len(purchase_orders)+1,product_id=pid+1,warehouse_id=wh+1,supplier_id=p['supplier_id'],ordered_date=str(d),expected_date=str(d+timedelta(days=lead)),
                        receipt_date=str(d+timedelta(days=actual_lead)),ordered_qty=qty,received_qty=0,unit_cost_paise=p['unit_cost_paise'],status="open")
                    purchase_orders.append(po)
                    arrivals[day+actual_lead].append((pid,wh,qty,len(purchase_orders)-1));on_order[pid,wh]+=qty
        if day==0 or (d+timedelta(days=1)).day==1 or day==days-1:
            for pid,p in enumerate(products):
                for wh in range(3):
                    ages=[0,0,0,0,0]
                    for receipt,q in layers[(pid,wh)]:
                        age=day-receipt
                        bucket=0 if age<=30 else 1 if age<=60 else 2 if age<=90 else 3 if age<=180 else 4
                        ages[bucket]+=q
                    snapshots.append(dict(snapshot_date=str(d),product_id=pid+1,warehouse_id=wh+1,on_hand_qty=int(stock[pid,wh]),reserved_qty=0,on_order_qty=int(on_order[pid,wh]),inventory_value_paise=int(stock[pid,wh])*p['unit_cost_paise'],age_0_30=ages[0],age_31_60=ages[1],age_61_90=ages[2],age_91_180=ages[3],age_180_plus=ages[4]))
    sales_df=pd.DataFrame(sales).sort_values('line_id').reset_index(drop=True)
    ret_df=pd.DataFrame(returns)
    # The date dimension includes original receipt layers and outstanding PO dates.
    dim_dates=pd.date_range(START-timedelta(days=400),END+timedelta(days=90))
    dim_date=pd.DataFrame([dict(date_key=str(d.date()),year=d.year,month=d.month,month_start=str(d.date().replace(day=1)),week_start=str((d-timedelta(days=d.weekday())).date()),day_of_week=d.weekday()+1,is_weekend=int(d.weekday()>=5)) for d in dim_dates])
    promotions=pd.DataFrame([dict(promotion_id=i+1,promotion=p) for i,p in enumerate(["Everyday pricing","Festive campaign","Weekend event","Marketplace growth campaign"])])
    target_rows=[]
    for mo in pd.date_range(START,END,freq='MS'):
        age=(mo.year-START.year)*12+mo.month-START.month
        total=5_700_000*100*(.85+.017*age)*(1.4 if mo.month in [10,11] else 1)
        for ch,share in enumerate([.37,.32,.21,.10]):
            for cat,cshare in enumerate([.19,.17,.14,.12,.10,.07,.16,.05]):
                seasonal=1.5 if cat in [4,5] and mo.month in [11,12,1,2] else 1
                for wh,wshare in enumerate([.40,.31,.29]):
                    target_rows.append(dict(month_start=str(mo.date()),channel_id=ch+1,category=CATEGORIES[cat],warehouse_id=wh+1,target_revenue_paise=int(total*share*cshare*wshare*seasonal),target_margin=.25))
    final_layers=[]
    for (pid,wh),ls in layers.items():
        for original,qty in ls:
            final_layers.append(dict(layer_id=len(final_layers)+1,product_id=pid+1,warehouse_id=wh+1,original_receipt_date=str(START+timedelta(days=original)),remaining_qty=qty,unit_cost_paise=products[pid]['unit_cost_paise']))
    tables={"dim_product":product,"dim_supplier":suppliers,"dim_channel":channels,"dim_warehouse":warehouses,"dim_customer":customers,"dim_date":dim_date,"dim_promotion":promotions,
            "fact_sales":sales_df,"fact_returns":ret_df,"fact_purchase_orders":pd.DataFrame(purchase_orders),"fact_inventory_movements":pd.DataFrame(movements),"fact_inventory_snapshot":pd.DataFrame(snapshots),"fact_sales_targets":pd.DataFrame(target_rows),"inventory_receipt_layers":pd.DataFrame(final_layers)}
    # Controlled corruptions are added only to the raw sales export.
    dirty=sales_df.copy()
    indices=np.arange(len(dirty));rng.shuffle(indices)
    blocks=[indices[i*24:(i+1)*24] for i in range(9)]
    dirty.loc[blocks[0],"order_date"]="not-a-date"
    dirty.loc[blocks[1],"order_date"]=pd.to_datetime(dirty.loc[blocks[1],"order_date"]).dt.strftime('%d/%m/%Y')
    dirty.loc[blocks[2],"customer_id"]=None
    dirty.loc[blocks[3],"product_id"]=999999
    dirty.loc[blocks[4],"unit_price_paise"]=-100
    dirty.loc[blocks[5],"ordered_qty"]=0
    dirty.loc[blocks[6],"discount_rate"]=1.2
    dirty.loc[blocks[7],"warehouse_id"]=None
    dirty.loc[blocks[8],"gross_sales_paise"]+=777
    dirty=pd.concat([dirty,dirty.iloc[indices[216:256]]],ignore_index=True)
    # A second raw return corruption verifies over-return handling.
    dirty_returns=ret_df.copy()
    if len(dirty_returns):
        dirty_returns.loc[dirty_returns.index[:12],"returned_qty"]=999
    for name,frame in tables.items():
        if name=="fact_sales": frame=dirty
        if name=="fact_returns": frame=dirty_returns
        frame.to_csv(raw/f"{name}.csv",index=False)
    # Immutable, authoritative simulated operational ledger is a reconciliation source.
    sales_df.to_csv(raw/"operational_sales_ledger.csv",index=False)
    ret_df.to_csv(raw/"operational_returns_ledger.csv",index=False)
    manifest=dict(seed=seed,start=str(START),end=str(END),orders=orders_count,order_lines=nlines,customers=len(customers),skus=nsku,source="Deterministic synthetic simulation; no Bene Kleed or real customer data",receipt_layers=len(final_layers),injected_rows=268)
    (raw/"generation_manifest.json").write_text(json.dumps(manifest,indent=2))
    return manifest


if __name__=="__main__":
    print(json.dumps(generate(Path(__file__).resolve().parents[1]),indent=2))
