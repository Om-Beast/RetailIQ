import fs from 'node:fs/promises';
import path from 'node:path';
import { PGlite } from '@electric-sql/pglite';
const root=process.cwd(), pg=new PGlite();
const started=performance.now(), checks=[];
await pg.waitReady;
await pg.exec(await fs.readFile('database/schema/001_create_tables.sql','utf8'));
const tables=JSON.parse(await fs.readFile('database/schema/table_order.json','utf8'));
await pg.exec('BEGIN');
try{
 for(const name of tables){const bytes=await fs.readFile(`data/processed/${name}.csv`);await pg.query(`COPY ${name} FROM '/dev/blob' WITH (FORMAT CSV, HEADER TRUE, NULL '')`,[],{blob:new Blob([bytes])});}
 await pg.exec('COMMIT');
}catch(e){await pg.exec('ROLLBACK');throw e;}
await pg.exec(await fs.readFile('database/views/reporting.sql','utf8'));
const summary=JSON.parse(await fs.readFile('data/processed/summary.json','utf8'));
const totals=(await pg.query('SELECT COUNT(*) lines,SUM(net_revenue_paise) revenue,SUM(contribution_paise) contribution FROM fact_sales')).rows[0];
checks.push({check:'PostgreSQL sales count',passed:+totals.lines===155069,observed:+totals.lines});
checks.push({check:'PostgreSQL vs Python net revenue paise',passed:+totals.revenue===summary.kpis.net_revenue_paise,observed:+totals.revenue});
checks.push({check:'PostgreSQL vs Python contribution paise',passed:+totals.contribution===summary.kpis.contribution_paise,observed:+totals.contribution});
const age=(await pg.query("SELECT SUM(remaining_qty*unit_cost_paise) value FROM inventory_receipt_layers WHERE DATE '2026-11-30'-original_receipt_date>90")).rows[0];
checks.push({check:'PostgreSQL FIFO ageing vs Python paise',passed:+age.value===summary.inventory.aged_capital_paise,observed:+age.value});
const catalog=JSON.parse(await fs.readFile('database/queries/catalog.json','utf8')),outputs=[];
const outDir=path.join(root,'database/outputs');await fs.mkdir(outDir,{recursive:true});
for(const item of catalog){
 const sql=await fs.readFile('database/queries/'+item.file,'utf8'),t=performance.now();const result=await pg.query(sql);
 await fs.writeFile(path.join(outDir,item.slug+'.json'),JSON.stringify(result.rows,null,2));
 outputs.push({...item,row_count:result.rows.length,elapsed_ms:Math.round(performance.now()-t),sample:result.rows.slice(0,5)});
 checks.push({check:`SQL ${item.number}: ${item.slug}`,passed:true,rows:result.rows.length});
 if(item.slug==='inventory_reconciliation')checks.push({check:'PostgreSQL all SKU warehouse movements reconcile',passed:result.rows.every(r=>+r.variance===0),positions:result.rows.length});
 if(item.slug==='return_fact_reconciliation')checks.push({check:'PostgreSQL independent returns reconcile',passed:+result.rows[0].mismatched_lines===0});
}
// Constraint rejection is actually exercised inside a rollback, not inferred from DDL text.
try{await pg.query('UPDATE fact_sales SET returned_qty=fulfilled_qty+1 WHERE line_id=1');checks.push({check:'Over-return CHECK rejects invalid data',passed:false});}catch{checks.push({check:'Over-return CHECK rejects invalid data',passed:true});}
const version=(await pg.query('SELECT version()')).rows[0].version;
await fs.writeFile('database/outputs/catalog_results.json',JSON.stringify(outputs,null,2));
await fs.mkdir('docs/validation',{recursive:true});
const report={engine:'PGlite: real PostgreSQL compiled to WebAssembly, embedded, not a networked PostgreSQL server',version,elapsed_seconds:Math.round((performance.now()-started)/10)/100,query_count:catalog.length,checks};
await fs.writeFile('docs/validation/postgres_results.json',JSON.stringify(report,null,2));
await pg.close();
console.log(JSON.stringify({engine:report.engine,query_count:catalog.length,checks_passed:checks.filter(x=>x.passed).length,total_checks:checks.length,elapsed_seconds:report.elapsed_seconds}));
if(checks.some(x=>!x.passed))process.exitCode=1;
