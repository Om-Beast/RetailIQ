export type Row = Record<string, any>;
export type Filters = { start: string; end: string; channel: string; category: string; warehouse: string };
export type Data = { meta: Row; sales: number[][]; inventory: number[][]; movements: (string|number)[][] };
export const DAY = 86400000;
export const ORIGIN = Date.parse('2024-12-01T00:00:00Z');
export const offset = (s: string) => Math.round((Date.parse(s + 'T00:00:00Z') - ORIGIN) / DAY);
export const iso = (n: number) => new Date(ORIGIN + n * DAY).toISOString().slice(0, 10);
export const money = (p: number, compact = true) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', notation: compact ? 'compact' : 'standard', maximumFractionDigits: compact ? 2 : 0 }).format(p / 100);
export const number = (n: number) => new Intl.NumberFormat('en-IN', { maximumFractionDigits: 1 }).format(n);
export const pct = (n: number | null | undefined) => n == null || !Number.isFinite(n) ? 'n.a.' : (n * 100).toFixed(1) + '%';
export const div = (n: number, d: number) => d ? n / d : null;
export const cols = ['day','order_id','product_id','customer_id','channel_id','warehouse_id','fulfilled_qty','net_units','gross_sales_paise','discount_paise','refund_paise','cogs_paise','channel_fee_paise','shipping_paise','return_cost_paise','status_code','promotion_id'];

export function selectRows(data: Data, f: Filters, start = f.start, end = f.end) {
  const lo = offset(start), hi = offset(end), products = data.meta.productMap;
  return data.sales.filter(r => r[0] >= lo && r[0] <= hi && (!f.channel || r[4] === +f.channel) && (!f.warehouse || r[5] === +f.warehouse) && (!f.category || products[r[2]].category === f.category));
}

export function summarise(rows: number[][]): Row {
  let gross=0,discount=0,refund=0,cogs=0,fee=0,shipping=0,returnCost=0,units=0,netUnits=0,cancelled=0,stockouts=0;
  const orders=new Set<number>(), customers=new Set<number>();
  for (const r of rows) {
    gross+=r[8];discount+=r[9];refund+=r[10];cogs+=r[11];fee+=r[12];shipping+=r[13];returnCost+=r[14];units+=r[6];netUnits+=r[7];
    if (r[6]) {orders.add(r[1]);customers.add(r[3]);}
    cancelled+= +(r[15]===1);stockouts+= +(r[15]===2);
  }
  const revenue=gross-discount-refund, profit=revenue-cogs, contribution=profit-fee-shipping-returnCost;
  return {gross,discount,refund,cogs,fee,shipping,returnCost,units,netUnits,revenue,profit,contribution,orders:orders.size,customers:customers.size,margin:div(profit,revenue),contributionMargin:div(contribution,revenue),returnRate:div(units-netUnits,units),aov:div(revenue,orders.size),cancelled,stockouts};
}

export function group(rows: number[][], key: (r:number[]) => string, label?: (key:string) => Row): Row[] {
  const groups=new Map<string,number[][]>();
  for(const r of rows) { const k=key(r);const g=groups.get(k);if(g)g.push(r);else groups.set(k,[r]); }
  return [...groups].map(([k,r])=>({key:k,...label?.(k),...summarise(r)}));
}

export function target(meta: Row, f: Filters) {
  let total=0;
  for(const t of meta.targets) {
    if(f.channel && t.channel_id!==+f.channel || f.warehouse && t.warehouse_id!==+f.warehouse || f.category && t.category!==f.category)continue;
    const a=Date.parse(t.month_start+'T00:00:00Z'), dt=new Date(a), b=Date.UTC(dt.getUTCFullYear(),dt.getUTCMonth()+1,0);
    const overlap=Math.max(0,Math.min(Date.parse(f.end+'T00:00:00Z'),b)-Math.max(Date.parse(f.start+'T00:00:00Z'),a)+DAY);
    total+=t.target_revenue_paise*overlap/(b-a+DAY);
  }
  return total;
}

export function inventoryRows(data:Data,f:Filters):Row[] {
  const hi=offset(f.end), snapshots=data.inventory;
  let snapshot=-1;
  for(const r of snapshots)if(r[0]<=hi && r[0]>snapshot)snapshot=r[0];
  if(snapshot<0)return [];
  const demand=new Map<string,{total:number,squares:number}>(),daily=new Map<string,number>();
  // Replenishment uses the complete channel mix and 90 calendar days at the snapshot.
  for(const s of data.sales)if(s[0]>=snapshot-89 && s[0]<=snapshot && s[6]) {const k=`${s[2]}:${s[5]}:${s[0]}`;daily.set(k,(daily.get(k)||0)+s[6]);}
  for(const [key,n] of daily) {const k=key.split(':').slice(0,2).join(':');const v=demand.get(k)||{total:0,squares:0};v.total+=n;v.squares+=n*n;demand.set(k,v);}
  return snapshots.filter(r=>r[0]===snapshot && (!f.warehouse||r[2]===+f.warehouse) && (!f.category || data.meta.productMap[r[1]].category===f.category)).map(r=>{
    const p=data.meta.productMap[r[1]], supplier=data.meta.supplierMap[p.supplier_id],v=demand.get(`${r[1]}:${r[2]}`)||{total:0,squares:0},mean=v.total/90,std=Math.sqrt(Math.max(0,v.squares/90-mean*mean));
    const safety=Math.ceil(1.65*std*Math.sqrt(supplier.lead_time_days+7)),reorderPoint=Math.ceil(mean*supplier.lead_time_days+safety),position=r[3]+r[4];
    const reorder=Math.ceil(Math.max(0,mean*(supplier.lead_time_days+7)+safety-position)/supplier.moq)*supplier.moq,cover=mean?r[3]/mean:null;
    const status=mean && cover!<supplier.lead_time_days?'Critical':r[9]>0&&(cover===null||cover>180)?'Overstock':reorder?'Review':'Healthy';
    return {...p,warehouse_id:r[2],warehouse:data.meta.warehouseMap[r[2]].warehouse,stock:r[3],on_order:r[4],snapshot:iso(snapshot),age30:r[5],age60:r[6],age90:r[7],age180:r[8],ageOld:r[9],value:r[3]*p.unit_cost_paise,aged:(r[8]+r[9])*p.unit_cost_paise,dead:v.total===0?r[9]*p.unit_cost_paise:0,daily:mean,demand90:v.total,cover,weeks:cover===null?null:cover/7,safety,reorderPoint,reorder,lead:supplier.lead_time_days,status};
  });
}

export function customerRows(rows:number[][],end:string):Row[] {
  const groups=new Map<number,{orders:Set<number>,last:number,first:number,revenue:number}>();
  for(const r of rows)if(r[6]){const c=groups.get(r[3])||{orders:new Set(),last:-1,first:99999,revenue:0};c.orders.add(r[1]);c.last=Math.max(c.last,r[0]);c.first=Math.min(c.first,r[0]);c.revenue+=r[8]-r[9]-r[10];groups.set(r[3],c);}
  const out=[...groups].map(([id,c])=>{const recency=offset(end)-c.last,frequency=c.orders.size,segment=recency<=45&&frequency>=8?'Champions':recency<=120&&frequency>=5?'Loyal':recency>120&&frequency>=3?'At risk':frequency===1&&recency<=60?'New':recency>240?'Hibernating':'Potential';return {id,recency,frequency,revenue:c.revenue,first:iso(c.first),segment};});
  for(const [key,score,reverse] of [['recency','r',true],['frequency','f',false],['revenue','m',false]] as [string,string,boolean][]) {
    const sorted=[...out].sort((a,b)=>(a as Row)[key]-(b as Row)[key]);
    // Average rank gives equal values equal quintile scores, matching Pandas rank.
    for(let i=0;i<sorted.length;){let j=i;while(j+1<sorted.length&&(sorted[j+1] as Row)[key]===(sorted[i] as Row)[key])j++;const rank=(i+j+2)/2;for(let k=i;k<=j;k++)(sorted[k] as Row)[score]=reverse?6-Math.ceil(rank/sorted.length*5):Math.ceil(rank/sorted.length*5);i=j+1;}
  }
  return out;
}

export function inventoryPerformance(data:Data,f:Filters):Row {
  const sampled=new Map<number,number>(),lo=offset(f.start),hi=offset(f.end);
  for(const r of data.inventory)if(r[0]>=lo&&r[0]<=hi&&(!f.warehouse||r[2]===+f.warehouse)&&(!f.category||data.meta.productMap[r[1]].category===f.category))sampled.set(r[0],(sampled.get(r[0])||0)+r[3]*data.meta.productMap[r[1]].unit_cost_paise);
  const average=sampled.size?[...sampled.values()].reduce((a,b)=>a+b,0)/sampled.size:null;
  const financial=summarise(selectRows(data,{...f,channel:''}));
  const turnover=average?financial.cogs/average:null,gmroi=average?financial.profit/average:null;
  const movements=data.movements.filter(r=>(!f.warehouse||r[2]===+f.warehouse)&&(!f.category||data.meta.productMap[r[1]].category===f.category));
  const supply=movements.filter(r=>Number(r[4])>0).reduce((a,r)=>a+Number(r[4]),0),shipped=-movements.filter(r=>r[3]==='sale').reduce((a,r)=>a+Number(r[4]),0);
  return {turnover,gmroi,daysInventory:turnover?(hi-lo+1)/turnover:null,samples:sampled.size,sellthrough:div(shipped,supply)};
}

export function cohortRows(rows:number[][],end:string):Row[] {
  const first=new Map<number,string>(),active=new Map<string,Set<number>>();
  for(const r of rows)if(r[6]){const month=iso(r[0]).slice(0,7),prev=first.get(r[3]);if(!prev||month<prev)first.set(r[3],month);}
  const sizes=new Map<string,number>();for(const m of first.values())sizes.set(m,(sizes.get(m)||0)+1);
  for(const r of rows)if(r[6]){const cohort=first.get(r[3])!,month=iso(r[0]).slice(0,7),k=cohort+':'+month;const set=active.get(k)||new Set();set.add(r[3]);active.set(k,set);}
  const months=[...sizes.keys()].sort().slice(-12);
  return months.map(cohort=>{const row:Row={cohort,size:sizes.get(cohort)};for(let p=0;p<12;p++){const d=new Date(cohort+'-01T00:00:00Z');d.setUTCMonth(d.getUTCMonth()+p);const m=d.toISOString().slice(0,7);row['m'+p]=m<=end.slice(0,7)?(active.get(cohort+':'+m)?.size||0)/row.size:null;}return row;});
}

export function makeRecommendations(inv:Row[],products:Row[],channels:Row[]):Row[] {
  const result:Row[]=[];
  for(const r of inv) {
    if(r.status==='Critical'&&r.reorder>0)result.push({id:`stock-${r.product_id}-${r.warehouse_id}`,priority:'Critical',problem:'Stock may run out before replenishment',entity:r.sku,category:r.category,warehouse:r.warehouse,metric:`${r.cover?.toFixed(1)} days cover / ${r.lead} day lead time`,action:`Review inbound orders and replenish ${r.reorder} units`,impact:null,assumptions:'90-day shipped demand, 1.65 service factor, fixed supplier lead time, 7-day review. Lost sales can understate demand.',source:`Snapshot ${r.snapshot}; SKU ${r.product_id}, warehouse ${r.warehouse_id}`});
    if(r.status==='Overstock')result.push({id:`age-${r.product_id}-${r.warehouse_id}`,priority:'High',problem:'Ageing receipts tie up working capital',entity:r.sku,category:r.category,warehouse:r.warehouse,metric:`${r.ageOld} units older than 180 days`,action:'Pause purchasing; check transfers and controlled clearance',impact:r.aged,assumptions:'Cost of stock >90 days old is exposure, not a forecast of recoverable cash.',source:`FIFO receipt layers, snapshot ${r.snapshot}`});
  }
  for(const r of products)if(r.units>=100&&r.returnRate>.24)result.push({id:'return-'+r.key,priority:'High',problem:'High observed unit return rate',entity:r.sku,category:r.category,warehouse:'Filtered scope',metric:pct(r.returnRate)+' of '+number(r.units)+' shipped units',action:'Inspect fit feedback, size guide and quality before promotion',impact:null,assumptions:'Minimum 100 shipped units. Recent returns are immature. Association is not causation.',source:'Selected sales cohort, SKU '+r.key});
  for(const r of channels)if(r.contributionMargin<.12)result.push({id:'channel-'+r.key,priority:'High',problem:'Channel fees and discounts erode margin',entity:r.channel,category:'Filtered scope',warehouse:'Filtered scope',metric:pct(r.contributionMargin)+' contribution margin',action:'Review fees and discount depth before adding acquisition spend',impact:null,assumptions:'Excludes fixed overhead and tax. Contracted fees remain payable after returns.',source:'Selected order lines, channel '+r.key});
  for(const dest of inv.filter(r=>r.status==='Critical')){
    const source=inv.filter(r=>r.product_id===dest.product_id&&r.warehouse_id!==dest.warehouse_id&&(r.cover===null||r.cover>90)&&r.stock>12).sort((a,b)=>b.stock-a.stock)[0];
    if(!source)continue;const spare=Math.max(0,source.stock-Math.ceil(source.daily*90)),quantity=Math.min(spare,Math.ceil(dest.daily*14));
    if(quantity>0)result.push({id:`transfer-${dest.product_id}-${dest.warehouse_id}`,priority:'High',problem:'Stock is imbalanced across fulfilment centres',entity:dest.sku,category:dest.category,warehouse:dest.warehouse,metric:`${dest.cover?.toFixed(1)} days destination cover; ${source.stock} units at ${source.warehouse}`,action:`Review a ${quantity}-unit transfer from ${source.warehouse} before purchasing`,impact:null,assumptions:'Source retains 90 days of observed demand. Destination receives up to 14 days. Transport cost, transit time, inbound POs and commitments require review.',source:`Snapshot ${dest.snapshot}; SKU ${dest.product_id}; warehouses ${source.warehouse_id}/${dest.warehouse_id}`});
  }
  return result.sort((a,b)=>(a.priority==='Critical'?-1:1)-(b.priority==='Critical'?-1:1)||(b.impact||0)-(a.impact||0));
}

export function csvDownload(rows:Row[],name:string) {
  if(!rows.length)return;
  const columns=Object.keys(rows[0]);
  const escape=(v:any)=>{let s=String(v??'');if(/^[=+@\t\r-]/.test(s)&&typeof v!=='number')s="'"+s;return '"'+s.replaceAll('"','""')+'"';};
  const text=[columns.map(escape).join(','),...rows.map(r=>columns.map(k=>escape(r[k])).join(','))].join('\r\n');
  const a=document.createElement('a'),url=URL.createObjectURL(new Blob(['\uFEFF'+text],{type:'text/csv;charset=utf-8'}));a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
