import PptxGenJS,{JSZip} from './vendor.mjs';
const MAX_ROWS=50001,MAX_COLS=128;
export function parseCSV(text){
 text=text.replace(/^\uFEFF/,'');const first=text.split(/\r?\n/,1)[0];const delimiter=[',',';','\t'].sort((a,b)=>first.split(b).length-first.split(a).length)[0];
 const rows=[];let row=[],field='',quoted=false;
 for(let i=0;i<text.length;i++){let c=text[i];if(c==='"'){if(quoted&&text[i+1]==='"'){field+='"';i++;}else quoted=!quoted;}else if(!quoted&&(c===delimiter||c==='\n'||c==='\r')){row.push(field);field='';if(c!==delimiter){if(c==='\r'&&text[i+1]==='\n')i++;if(row.some(v=>v.trim()))rows.push(row);row=[];if(rows.length>MAX_ROWS)throw Error('Too many rows (limit: 50,000 measurements).');}}else field+=c;}
 if(quoted)throw Error('Unclosed CSV quote.');row.push(field);if(row.some(v=>v.trim()))rows.push(row);return rows;
}
const xmlDoc=s=>{const d=new DOMParser().parseFromString(s,'application/xml');if(d.querySelector('parsererror'))throw Error('Invalid Excel XML.');return d;};
const all=(node,name)=>Array.from(node.getElementsByTagNameNS('*',name));
const first=(node,name)=>all(node,name)[0];
const colIndex=ref=>{let n=0;for(const q of (ref.match(/^[A-Z]+/)||['A'])[0])n=n*26+q.charCodeAt(0)-64;return n-1;};
export async function parseXLSX(bytes){
 const z=await JSZip.loadAsync(bytes);let sum=0;for(const f of Object.values(z.files)){sum+=f._data?.uncompressedSize||0;if(sum>50_000_000)throw Error('Workbook expands beyond 50 MB.');}
 const get=async(p)=>{let f=z.file(p);if(!f)throw Error('Missing Excel part: '+p);return xmlDoc(await f.async('text'));};
 const wb=await get('xl/workbook.xml'),rels=await get('xl/_rels/workbook.xml.rels');
 const paths=new Map(all(rels,'Relationship').map(e=>[e.getAttribute('Id'),e.getAttribute('Target')]));
 let shared=[];if(z.file('xl/sharedStrings.xml'))shared=all(await get('xl/sharedStrings.xml'),'si').map(si=>all(si,'t').map(t=>t.textContent).join(''));
 let sheets=[];
 for(const s of all(wb,'sheet').slice(0,24)){
  const rid=s.getAttributeNS('http://schemas.openxmlformats.org/officeDocument/2006/relationships','id')||s.getAttribute('r:id');
  const dest=paths.get(rid);if(!dest||dest.includes('..')||!dest.endsWith('.xml'))continue;
  const p=dest.startsWith('/')?dest.slice(1):'xl/'+dest;
  if(!p.startsWith('xl/worksheets/'))continue;
  const doc=await get(p),rows=[];
  for(const r of all(doc,'row')){const row=[];for(const c of all(r,'c')){const i=colIndex(c.getAttribute('r')||'A');if(i>=MAX_COLS)continue;const t=c.getAttribute('t'),v=first(c,'v')?.textContent??'';row[i]=t==='s'?(shared[Number(v)]??''):t==='inlineStr'?all(c,'t').map(n=>n.textContent).join(''):v;}if(row.some(x=>String(x??'').trim()))rows.push(row);if(rows.length>MAX_ROWS)throw Error('Sheet exceeds 50,000 measurement rows.');}
  if(rows.length>=2)sheets.push({name:s.getAttribute('name')||'Sheet',rows});
 }
 if(!sheets.length)throw Error('No readable worksheet with data.');return sheets;
}
// Headers normalize common separators, including underscore-delimited instrument exports.
export function inferUnits(time,voltage,current){
 const tokens=h=>String(h??'').toLowerCase().replace(/[µμ]/g,'u').split(/[^a-z0-9]+/);
 const t=tokens(time),v=tokens(voltage),i=tokens(current);
 const has=(a,...b)=>b.some(x=>a.includes(x));
 return {timeUnit:has(t,'min','mins','minute','minutes')?'min':has(t,'h','hr','hrs','hour','hours')?'h':has(t,'d','day','days')?'day':'s',
 vUnit:has(v,'mv','millivolt','millivolts')?'mV':'V',
 iUnit:has(i,'ua','microamp','microamps','microampere','microamperes')?'uA':has(i,'a','amp','amps','ampere','amperes')?'A':'mA'};
}
function timeValue(x,unit){x=String(x??'').trim();if(x.includes(':')){let items=x.split(':');if(items.some(n=>!n.trim()))throw Error('Invalid time string');let p=items.map(Number);if(p.length<2||p.length>3||p.some(n=>!Number.isFinite(n)||n<0)||p.slice(1).some(n=>n>=60))throw Error('Invalid time string');return p.reduce((a,b)=>a*60+b,0);}if(x==='')throw Error('Missing time');return Number(x)*({s:1,min:60,h:3600,day:86400}[unit]);}
export function extract(rows,m){
 if(!rows||rows.length<3)throw Error('A header and at least two measurement rows are required.');
 if(new Set([m.t,m.v,m.i]).size!==3)throw Error('Select three different columns.');
 const points=[];for(let n=1;n<rows.length;n++){const r=rows[n];if(r.every(x=>String(x??'').trim()===''))continue;
  let t,v,i;try{t=timeValue(r[m.t],m.timeUnit);if(String(r[m.v]??'').trim()===''||String(r[m.i]??'').trim()==='')throw Error('Missing measurement');v=Number(r[m.v])*(m.vUnit==='mV'?0.001:1);i=Number(r[m.i])*(m.iUnit==='A'?1000:m.iUnit==='uA'?0.001:1);if(![t,v,i].every(x=>Number.isFinite(x)&&x>=0)||points.length&&t<=points.at(-1).t)throw Error('Values must be nonnegative; time strictly increasing');}catch(e){throw Error('Row '+(n+1)+': '+e.message);}
  points.push({t,v,i});if(points.length>=MAX_ROWS)throw Error('Too many measurements.');
 }
 if(points.length<2)throw Error('At least two valid measurements required.');return points;
}
export function analyze(name,raw,opts={}){
 if(!Array.isArray(raw)||raw.length<2||raw.length>=MAX_ROWS||raw.some((p,i)=>!p||![p.t,p.v,p.i].every(x=>Number.isFinite(x)&&x>=0)||(i>0&&p.t<=raw[i-1].t)))throw Error('Invalid measurement sequence.');
 const passPct=opts.passPct??75,partialPct=opts.partialPct??50;
 if(![passPct,partialPct].every(Number.isFinite)||partialPct<0||passPct<=partialPct||passPct>100)throw Error("Capacity thresholds require 0 ≤ partial < pass ≤ 100.");
 const cutoff=opts.cutoff??null,limit=opts.duration??null,reference=opts.reference??null,initial=opts.initial??null;
 if(initial!==null&&(!Number.isFinite(initial)||initial<0||initial>100||reference===null))throw Error("Initial SOC must be 0–100% and requires reference capacity.");
 for(const [n,v] of Object.entries({cutoff,limit,reference}))if(v!==null&&(!Number.isFinite(v)||v<=0))throw Error(n+' must be positive.');
 let points=[raw[0]],reason='End of data',first=raw[0].t;
 if(cutoff!==null&&raw[0].v<=cutoff)reason='Voltage cutoff';
 else for(let j=1;j<raw.length;j++){let a=raw[j-1],b=raw[j],f=1,why=null;
  if(cutoff!==null&&a.v>cutoff&&b.v<=cutoff){f=(a.v-cutoff)/(a.v-b.v);why='Voltage cutoff';}
  if(limit!==null&&a.t<first+limit&&b.t>=first+limit){let g=(first+limit-a.t)/(b.t-a.t);if(g<f||why===null){f=g;why='Duration limit';}}
  points.push({t:a.t+(b.t-a.t)*f,v:a.v+(b.v-a.v)*f,i:a.i+(b.i-a.i)*f});if(why){reason=why;break;}
 }
 let q=0,e=0;for(let j=1;j<points.length;j++){let a=points[j-1],b=points[j],dt=b.t-a.t;q+=dt*(a.i+b.i)/7200;e+=dt*(a.v*a.i+b.v*b.i)/7200;}
 const seconds=points.at(-1).t-first;if(![seconds,q,e].every(Number.isFinite))throw Error('Numerical overflow.');
 const checks=[];for(const [label,min,val,unit] of [['Capacity',opts.minQ,q,'mAh'],['Duration',opts.minT,seconds/60,'min']])if(min!=null){if(!Number.isFinite(min)||min<0)throw Error(label+' minimum invalid.');checks.push({label,min,val,unit,pass:val>=min||Math.abs(val-min)<=1e-12*Math.max(1,Math.abs(val),Math.abs(min))});}
 const pct=reference===null?null:100*q/reference, remaining=initial===null?null:initial-pct;
 if(pct!==null&&!Number.isFinite(pct))throw Error('Reference percentage overflow.');
 const soc=remaining!==null&&remaining>=-1e-9?Math.max(0,remaining):null;
 return {name,points,originalCount:raw.length,seconds,q,e,mean:seconds?q*3600/seconds:0,startV:points[0].v,endV:points.at(-1).v,minV:points.reduce((v,p)=>Math.min(v,p.v),Infinity),reason,reference,initial,pct,soc,passPct,partialPct,grade:capacityGrade(pct,passPct,partialPct),checks,verdict:checks.length?checks.every(c=>c.pass)?'PASS':'FAIL':'Not set'};
}
// One trace row per analyzed sample, including any interpolated endpoint.
export function cumulativeTrace(run){
 let q=0,e=0;return run.points.map((p,j)=>{if(j){const a=run.points[j-1],dt=p.t-a.t;q+=dt*(a.i+p.i)/7200;e+=dt*(a.v*a.i+p.v*p.i)/7200;}
 const pct=run.reference===null?null:q/run.reference*100;
 const soc=run.soc===null?null:Math.max(0,run.initial-pct);
 return {t:p.t-run.points[0].t,v:p.v,i:p.i,q,e,pct,soc};
 });
}
export const fmt=(n,d=3)=>Number(n).toLocaleString('en-US',{maximumFractionDigits:d,useGrouping:false});
export function capacityGrade(pct,pass=75,partial=50){if(pct===null)return "NOT EVALUATED";const ge=(a,b)=>a>=b||Math.abs(a-b)<=1e-12*Math.max(1,Math.abs(a),Math.abs(b));return ge(pct,pass)?"PASS":ge(pct,partial)?"PARTIALLY ACCEPTABLE":"NOT ACCEPTABLE";}
export const voltageFmt=n=>Number(n).toFixed(3);
export const socFmt=n=>n===null?"N/A":Number(n).toFixed(2)+"%";
export function reducePlot(points,max=1000){if(points.length<=max)return points;let out=[points[0]],size=(points.length-2)/Math.floor((max-2)/4);for(let k=0;k<Math.floor((max-2)/4);k++){let a=1+Math.floor(k*size),b=Math.min(points.length-1,1+Math.floor((k+1)*size));let ix=[a,a,a,a];for(let j=a;j<b;j++){if(points[j].v<points[ix[0]].v)ix[0]=j;if(points[j].v>points[ix[1]].v)ix[1]=j;if(points[j].i<points[ix[2]].i)ix[2]=j;if(points[j].i>points[ix[3]].i)ix[3]=j;}for(let n of [...new Set(ix)].sort((a,b)=>a-b))out.push(points[n]);}out.push(points.at(-1));return out;}
const C={navy:'122B39',teal:'0A827C',blue:'166A9C',mint:'76DCCE',ink:'173249',muted:'52677D',pale:'F0F5F7',line:'D9E4E9',white:'FFFFFF'};
function tx(slide,text,x,y,w,h,opt={}){slide.addText(String(text),{x,y,w,h,fontFace:'Aptos',fontSize:14,color:C.ink,margin:0,breakLine:false,fit:'shrink',...opt});}
function heading(slide,title,sub){slide.background={color:C.white};tx(slide,title,.65,.40,12.05,.55,{fontSize:30,bold:true});tx(slide,sub,.65,1.07,12.05,.35,{fontSize:13,color:C.muted});slide.addShape('line',{x:.65,y:1.55,w:12.05,h:0,line:{color:C.line,width:1}});}
function footer(slide,n,source){tx(slide,source+' · OpenBench Lab by Bivab',.65,7.10,11.2,.23,{fontSize:10,color:C.muted});tx(slide,n,12.0,7.10,.65,.23,{align:'right',fontSize:10,color:C.muted});}
export async function makePptx(runs,settings={}){
 const ppt=new PptxGenJS();ppt.layout='LAYOUT_WIDE';ppt.author='OpenBench Lab by Bivab';ppt.subject='Electronics discharge validation';ppt.title='Battery discharge report';
 let cover=ppt.addSlide();cover.background={color:C.navy};cover.addShape('rect',{x:0,y:0,w:.23,h:7.5,fill:{color:C.mint},line:{color:C.mint}});tx(cover,'OpenBench Lab by Bivab',.85,.75,10,.35,{fontSize:17,color:C.mint,bold:true});tx(cover,'Battery discharge\nvalidation report',.85,1.9,11.7,2,{fontSize:48,bold:true,color:C.white});tx(cover,`${runs.length} dataset${runs.length===1?'':'s'}  |  ${settings.title||'Measured-data analysis'}`,.88,4.3,11.4,.68,{fontSize:20,color:'C5DAE3'});tx(cover,new Date().toISOString().slice(0,10),.88,6.5,9,.34,{fontSize:14,color:'C5DAE3'});
 let slide=ppt.addSlide();heading(slide,'Discharge results','Measured intervals, delivered charge and energy');let rows=[['Dataset','Duration (min)','Capacity (mAh)','Energy (mWh)','End voltage (V)','Delivered %','Capacity grade','Est. final SOC','Other checks'],...runs.map(r=>[r.name,fmt(r.seconds/60),fmt(r.q),fmt(r.e),voltageFmt(r.endV),socFmt(r.pct),r.grade,socFmt(r.soc),r.verdict])];slide.addTable(rows,{x:.65,y:1.9,w:12.05,colW:[1.85,1.15,1.15,1.15,1.2,1.15,1.85,1.25,1.3],rowH:.49,fontFace:'Aptos',fontSize:10,color:C.ink,border:{pt:.5,color:C.line},fill:{color:C.pale},autoPage:false,firstRow:true});tx(slide,'Only compare runs with equivalent test conditions. End of data does not imply complete discharge.',.65,6.55,12,.35,{fontSize:13,color:C.muted});footer(slide,2,'Source: imported datasets, analyzed interval only');
 for(let j=0;j<runs.length;j++){
  let r=runs[j],p=reducePlot(r.points),s=ppt.addSlide();heading(s,'Voltage and current profiles',r.name.slice(0,110)+'  |  '+r.reason);let x=p.map(a=>(a.t-p[0].t)/60);
  let config={x:.65,y:2.05,w:5.9,h:3.75,showLegend:false,showTitle:false,showValue:false,showCatAxisTitle:true,catAxisTitle:'Elapsed time (min)',showValAxisTitle:true,catAxisLabelFontSize:10,valAxisLabelFontSize:10,catAxisTitleFontSize:11,valAxisTitleFontSize:11,catAxisMinVal:0,valAxisMinVal:0,lineSize:2,lineDataSymbol:'none',showBorder:false,chartColors:[C.blue],catGridLine:{color:C.line},valGridLine:{color:C.line}};
  tx(s,'Loaded voltage (V)',.65,1.77,5.9,.28,{fontSize:16,bold:true});tx(s,'Discharge current (mA)',6.8,1.77,5.85,.28,{fontSize:16,bold:true});
  s.addChart(ppt.ChartType.scatter,[{name:'Elapsed time (min)',values:x},{name:'Loaded voltage (V)',values:p.map(a=>a.v)}],{...config,valAxisTitle:'Voltage (V)',valAxisNumFmt:'0.000'});
  s.addChart(ppt.ChartType.scatter,[{name:'Elapsed time (min)',values:x},{name:'Discharge current (mA)',values:p.map(a=>a.i)}],{...config,x:6.8,w:5.85,valAxisTitle:'Current (mA)',chartColors:[C.teal]});
  tx(s,`Delivered charge: ${fmt(r.q)} mAh      Energy: ${fmt(r.e)} mWh      Analysis duration: ${fmt(r.seconds/60)} min`,.65,6.12,12,.36,{fontSize:17,bold:true});tx(s,"Delivered: "+socFmt(r.pct)+" · "+r.grade+"    |    Estimated final SOC: "+socFmt(r.soc),.65,6.48,12,.30,{fontSize:18,bold:true,color:C.teal});tx(s,p.length<r.points.length?'Chart uses sampled extrema; integration uses every analyzed measurement.':`${r.points.length} plotted measurements (including any interpolated endpoint).`,.65,6.83,12,.19,{fontSize:12,color:C.muted});footer(s,j+3,'Source: '+r.name.slice(0,110));
 }
 let s=ppt.addSlide();heading(s,'Method and acceptance','Capacity screening and estimated remaining SOC');let lines=[`Voltage cutoff: ${settings.cutoff!=null?voltageFmt(settings.cutoff):'Not set'}${settings.cutoff!=null?' V':''}`,`Duration limit: ${settings.duration!=null?fmt(settings.duration/60)+' min':'Not set'}`,`Minimum delivered capacity: ${settings.minQ??'Not set'}${settings.minQ!=null?' mAh':''}`,`Minimum analyzed duration: ${settings.minT??'Not set'}${settings.minT!=null?' min':''}`,`Reference capacity: ${settings.reference??'Not set'}${settings.reference!=null?' mAh':''}`,`Initial SOC: ${socFmt(settings.initial??null)}`,`Capacity screening: ≥${settings.passPct??75}% pass; ≥${settings.partialPct??50}% partial; below partial not acceptable. Illustrative only.`];
 tx(s,lines.join('\n'),.7,1.95,5.55,4.1,{fontSize:14,breakLine:false,paraSpaceAfter:12});tx(s,'Calculation',6.65,1.95,5.8,.4,{fontSize:20,bold:true});tx(s,'Charge: trapezoidal integration of current\n\nEnergy: trapezoidal integration of sampled power\n\nCutoff and duration crossings: linear interpolation\n\nDelivered % = 100 × delivered mAh / reference.\n\nEstimated final SOC = initial SOC − 100 × delivered mAh / reference mAh. N/A if inputs unknown or inconsistent. Not a validated SOC model.',6.65,2.48,5.8,3.4,{fontSize:16});tx(s,'Data stays in the browser. Verify measurement units, test conditions and acceptance limits before sharing.',.65,6.57,12,.34,{fontSize:13,color:C.muted});footer(s,runs.length+3,'Method: OpenBench Lab discharge integration');
 return ppt.write({outputType:'arraybuffer'});
}

// Native OOXML workbook, no remote libraries. Strings are inline text, never formulas.
export async function makeXlsx(runs,settings={}){
 const z=new JSZip(),M='http://schemas.openxmlformats.org/spreadsheetml/2006/main',R='http://schemas.openxmlformats.org/officeDocument/2006/relationships',P='http://schemas.openxmlformats.org/package/2006/relationships';
 const esc=x=>String(x).replace(/[\x00-\x08\x0b\x0c\x0e-\x1f]/g,'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
 const sheet=(rows)=>'<worksheet xmlns="'+M+'"><cols><col min="1" max="1" width="34" customWidth="1"/><col min="2" max="14" width="22" customWidth="1"/></cols><sheetData>'+rows.map((row,i)=>'<row r="'+(i+1)+'">'+row.map((v,j)=>{let ref=String.fromCharCode(65+j)+(i+1);return v===null||v===undefined?'':typeof v==='number'&&Number.isFinite(v)?'<c r="'+ref+'"><v>'+v+'</v></c>':'<c r="'+ref+'" t="inlineStr"><is><t xml:space="preserve">'+esc(v)+'</t></is></c>'}).join('')+'</row>').join('')+'</sheetData></worksheet>';
 let sheets=[['Summary',[['OpenBench Lab by Bivab'],['Report',settings.title||'Measured-data analysis'],['Cutoff (V)',settings.cutoff],['Time limit (s)',settings.duration],['Reference (mAh)',settings.reference],['Initial SOC (%)',settings.initial],['Pass (%)',settings.passPct??75],['Partial (%)',settings.partialPct??50],['Min capacity (mAh)',settings.minQ],['Min duration (min)',settings.minT],[],['Dataset','Duration (s)','Capacity (mAh)','Energy (mWh)','End voltage (V)','Delivered (%)','Capacity grade','Remaining SOC (%)','End reason','Other checks'],...runs.map(r=>[r.name,r.seconds,r.q,r.e,r.endV,r.pct,r.grade,r.soc,r.reason,r.verdict]),[],['SOC is conditional on suitable reference capacity and known initial SOC.']]],...runs.map((r,i)=>['Trace '+(i+1),[['OpenBench Lab by Bivab'],['Dataset',r.name],['Elapsed (s)','Voltage (V)','Current (mA)','Charge (mAh)','Energy (mWh)','Delivered (%)','Remaining SOC (%)'],...cumulativeTrace(r).map(p=>[p.t,p.v,p.i,p.q,p.e,p.pct,p.soc])]])];
 z.file('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'+sheets.map((_,i)=>'<Override PartName="/xl/worksheets/sheet'+(i+1)+'.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>').join('')+'</Types>');
 z.file('_rels/.rels','<Relationships xmlns="'+P+'"><Relationship Id="rId1" Type="'+R+'/officeDocument" Target="xl/workbook.xml"/></Relationships>');
 z.file('xl/workbook.xml','<workbook xmlns="'+M+'" xmlns:r="'+R+'"><sheets>'+sheets.map(([n],i)=>'<sheet name="'+esc(n)+'" sheetId="'+(i+1)+'" r:id="rId'+(i+1)+'"/>').join('')+'</sheets></workbook>');
 z.file('xl/_rels/workbook.xml.rels','<Relationships xmlns="'+P+'">'+sheets.map((_,i)=>'<Relationship Id="rId'+(i+1)+'" Type="'+R+'/worksheet" Target="worksheets/sheet'+(i+1)+'.xml"/>').join('')+'</Relationships>');
 sheets.forEach(([,rows],i)=>z.file('xl/worksheets/sheet'+(i+1)+'.xml',sheet(rows)));
 return z.generateAsync({type:'arraybuffer',compression:'DEFLATE'});
}
