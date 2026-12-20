import {readFileSync} from 'node:fs';
import {analyze,cumulativeTrace,parseCSV,extract} from '../web/engine.mjs';
let out={};
for(const id of ['a','b']){
 const rows=parseCSV(readFileSync(new URL('../web/sample_cell_'+id+'.csv',import.meta.url),'utf8'));
 const run=analyze(id,extract(rows,{t:0,v:1,i:2,timeUnit:'s',vUnit:'V',iUnit:'mA'}),{cutoff:2.2,reference:9,initial:100});
 out[id]=cumulativeTrace(run).map(p=>[p.t,p.v,p.i,p.q,p.e,p.pct,p.soc]);
}
console.log(JSON.stringify(out));
