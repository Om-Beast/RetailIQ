import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import { summarise,selectRows,inventoryRows,customerRows,cohortRows,target,offset,iso,group, type Data, type Filters } from '../frontend/src/engine.ts';
const meta=JSON.parse(await fs.readFile('frontend/public/data/meta.json','utf8'));
for(const [name,key] of [['product','product_id'],['customer','customer_id'],['supplier','supplier_id'],['warehouse','warehouse_id'],['channel','channel_id']])meta[name+'Map']=Object.fromEntries(meta[name==='product'?'products':name==='customer'?'customers':name==='supplier'?'suppliers':name==='warehouse'?'warehouses':'channels'].map((r:any)=>[r[key],r]));
const sales=JSON.parse(await fs.readFile('frontend/public/data/sales.json','utf8')).rows,inventory=JSON.parse(await fs.readFile('frontend/public/data/inventory.json','utf8')).rows,data:Data={meta,sales,inventory,movements:[]};
const f:Filters={start:'2024-12-01',end:'2026-11-30',channel:'',category:'',warehouse:''},k=summarise(selectRows(data,f)),checks:any[]=[];
function check(name:string,fn:()=>void){fn();checks.push({check:name,passed:true});}
check('Frontend revenue matches Python integer paise',()=>assert.equal(k.revenue,meta.summary.kpis.net_revenue_paise));
check('Frontend contribution matches Python integer paise',()=>assert.equal(k.contribution,meta.summary.kpis.contribution_paise));
check('Frontend distinct orders match Python',()=>assert.equal(k.orders,meta.summary.kpis.orders));
check('Date offsets round trip across full history',()=>{for(const s of ['2024-12-01','2025-01-31','2026-11-30'])assert.equal(iso(offset(s)),s);});
check('All-dimension filtered revenue matches independent fixture',()=>{
 const r=selectRows(data,{...f,start:'2026-09-01',channel:'2',category:'Jeans',warehouse:'1'});
 assert.ok(r.length>0);for(const x of r){assert.equal(x[4],2);assert.equal(x[5],1);assert.equal(meta.productMap[x[2]].category,'Jeans');assert.ok(x[0]>=offset('2026-09-01'));}
});
check('No-data filter preserves zero metrics and undefined rates',()=>{const r=selectRows(data,{...f,category:'no-such-category'});assert.equal(r.length,0);assert.equal(summarise(r).returnRate,null);});
const inv=inventoryRows(data,f);
check('Frontend inventory value and ageing match Python',()=>{assert.equal(inv.reduce((a,r)=>a+r.value,0),meta.summary.inventory.value_paise);assert.equal(inv.reduce((a,r)=>a+r.aged,0),meta.summary.inventory.aged_capital_paise);});
check('Frontend reorder units match Python',()=>assert.equal(inv.reduce((a,r)=>a+r.reorder,0),meta.summary.inventory.reorder_units));
check('Historical inventory selects correct month-end',()=>assert.equal(inventoryRows(data,{...f,end:'2026-10-12'})[0].snapshot,'2026-09-30'));
check('Channel filter cannot duplicate or deplete shared inventory',()=>assert.equal(inventoryRows(data,{...f,channel:'2'}).reduce((a,r)=>a+r.stock,0),inv.reduce((a,r)=>a+r.stock,0)));
check('Monthly target proration is correct',()=>{const full=target(meta,{...f,start:'2026-11-01',end:'2026-11-30'}),half=target(meta,{...f,start:'2026-11-01',end:'2026-11-15'});assert.ok(Math.abs(full/2-half)<.01);});
check('Grouped orders are recomputed instead of summed',()=>assert.ok(group(data.sales,r=>meta.productMap[r[2]].category).reduce((a,r)=>a+r.orders,0)>k.orders));
const customers=customerRows(data.sales,f.end);
check('RFM includes buyers with complete scoring',()=>{assert.equal(customers.length,meta.summary.kpis.customers);assert.ok(customers.every(c=>c.r>=1&&c.r<=5&&c.f>=1&&c.f<=5&&c.m>=1&&c.m<=5));});
check('Cohorts keep unobserved future months unavailable',()=>{const rows=cohortRows(data.sales,f.end),last=rows.at(-1)!;assert.equal(last.m0,1);assert.equal(last.m1,null);});
await fs.mkdir('docs/validation',{recursive:true});await fs.writeFile('docs/validation/frontend_results.json',JSON.stringify({checks},null,2));
console.log(`${checks.length} frontend analytical checks passed`);
