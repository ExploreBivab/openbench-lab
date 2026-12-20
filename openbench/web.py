"""Local-only dashboard. CSV data stays on the user's machine."""
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
from .core import read_csv, analyze, evaluate
from .report import render

MAX_BODY=2_000_000
DEMO="time_s,voltage_v,current_ma\n0,3.10,10\n600,3.03,10\n1200,2.93,10\n1800,2.75,10\n2400,2.30,10\n3000,1.90,10\n"
PAGE=r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>OpenBench Lab — Discharge analysis</title>
<style>
*{box-sizing:border-box} :root{color-scheme:light;--ink:#192e42;--muted:#526578;--accent:#086f82;--edge:#d8e2eb}
body{margin:0;background:#eef3f7;color:var(--ink);font:15px system-ui,-apple-system,sans-serif}button,input,textarea{font:inherit} header{background:#142c3d;color:white;padding:24px max(5vw,18px)}.brand{font-size:23px;letter-spacing:-.5px;font-weight:750}.logo{display:inline-flex;width:31px;height:31px;background:#70e0d1;color:#142c3d;align-items:center;justify-content:center;border-radius:7px;margin-right:10px;font-weight:bold}.sub{font-size:13px;color:#adc5d1;margin:7px 0 0 41px}main{max-width:1320px;padding:30px 20px;margin:auto}h1{font-size:30px;margin:0 0 6px;letter-spacing:-.8px}h2{font-size:17px;margin:0 0 16px}.hint{color:var(--muted);line-height:1.55;font-size:13px;margin:6px 0 15px}.layout{display:grid;grid-template-columns:minmax(300px,370px) minmax(0,1fr);gap:20px;align-items:start;margin-top:25px}.panel{background:white;border:1px solid var(--edge);border-radius:13px;padding:20px;box-shadow:0 5px 18px #273f5d09}.formrow{display:grid;grid-template-columns:1fr 1fr;gap:12px}label{display:block;font-size:13px;font-weight:650;margin-top:14px;margin-bottom:5px}input,textarea{width:100%;border:1px solid #c7d5df;border-radius:7px;background:white;color:var(--ink);padding:10px}textarea{min-height:144px;resize:vertical;font:12px ui-monospace,monospace}input:focus,textarea:focus,button:focus-visible{outline:2px solid #0b899a;outline-offset:2px}button{border:1px solid #bed0da;border-radius:7px;padding:10px 13px;background:white;color:var(--ink);cursor:pointer;font-weight:650}button.primary{background:#087d8f;border-color:#087d8f;color:white;width:100%;margin-top:17px}button:disabled{opacity:.5;cursor:not-allowed}.actions{display:flex;gap:8px;flex-wrap:wrap}#status{font-size:13px;min-height:22px;color:#ab3030}.empty{padding:60px 20px;text-align:center;background:white;border:1px dashed #b3c4d0;border-radius:12px;color:var(--muted)}.empty strong{font-size:22px;color:var(--ink);display:block;margin-bottom:8px}.toolbar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;margin-bottom:10px}.toolbar h2{margin:0}iframe{border:1px solid var(--edge);width:100%;min-height:900px;height:75vh;background:#edf2f7;border-radius:12px}footer{color:var(--muted);font-size:12px;padding:20px 0}details{margin-top:18px;border-top:1px solid var(--edge);padding-top:15px}summary{cursor:pointer;font-weight:650;font-size:13px}@media(max-width:780px){.layout{grid-template-columns:1fr}main{padding:20px 12px}header{padding:20px 15px}iframe{min-height:900px}}
</style></head><body>
<header><div class="brand"><span class="logo">∿</span>OpenBench Lab</div><div class="sub">Offline electronics validation</div></header>
<main><h1>Discharge analysis</h1><p class="hint">Import time-series measurements and generate a portable, reproducible test report.</p>
<div class="layout"><form class="panel" id="form">
<h2>Measurement data</h2><label for="file">CSV file</label><input id="file" type="file" accept=".csv,text/csv">
<p class="hint">Required headers: time_s, voltage_v, current_ma. Elapsed time in seconds; current positive for discharge.</p>
<div class="actions"><button type="button" id="demo">Load synthetic example</button></div>
<label for="csv">CSV preview / paste</label><textarea id="csv" required placeholder="time_s,voltage_v,current_ma&#10;0,3.0,10&#10;60,2.9,10"></textarea>
<h2 style="margin:20px 0 5px">Analysis settings</h2>
<div class="formrow"><div><label for="cutoff">Cutoff voltage (V)</label><input id="cutoff" type="number" min="0.000001" step="any" placeholder="Optional"></div><div><label for="duration">Time limit (min)</label><input id="duration" type="number" min="0.000001" step="any" placeholder="Optional"></div></div>
<label for="reference">Reference capacity (mAh)</label><input id="reference" type="number" min="0.000001" step="any" placeholder="Rated capacity from datasheet"><label for="initial">Initial SOC (%)</label><input id="initial" type="number" min="0" max="100" step="any" placeholder="Known starting SOC"><p class="hint">Use 100 only if the cell is known to start fully charged. Estimated final SOC requires both inputs.</p>
<label for="passpct">Capacity pass threshold (%)</label><input id="passpct" type="number" min="0" max="100" value="75" step="any"><label for="partialpct">Partial threshold (%)</label><input id="partialpct" type="number" min="0" max="100" value="50" step="any"><p class="hint">Illustrative delivery screening, not remaining SOC. Set 80% for a stricter approved protocol.</p><details><summary>Additional acceptance criteria (optional)</summary><label for="minq">Minimum delivered capacity (mAh)</label><input id="minq" type="number" min="0" step="any"><label for="mint">Minimum duration (min)</label><input id="mint" type="number" min="0" step="any"></details>
<button class="primary" id="run" type="submit">Analyze dataset</button><p id="status" role="status" aria-live="polite"></p></form>
<div><div class="toolbar"><h2>Analysis report</h2><div class="actions"><button id="html" disabled>Export HTML</button><button id="json" disabled>Export JSON</button></div></div><div id="empty" class="empty"><strong>No dataset analyzed</strong>Choose a CSV or load the synthetic example to start.</div><iframe title="Analysis report" id="preview" sandbox hidden></iframe></div></div>
<footer>OpenBench Lab v0.3.0 · All analysis runs locally. Results are measured-interval estimates, not battery certification.</footer></main>
<script>
"use strict";
const $=id=>document.getElementById(id);
let report=null,name="pasted-data.csv";
function resetReport(){report=null;$("html").disabled=true;$("json").disabled=true;$("preview").hidden=true;$("empty").hidden=false;}
$("file").addEventListener("change",async e=>{const f=e.target.files[0];if(!f)return;if(f.size>1500000){$("status").textContent="File too large (1.5 MB limit).";return;}try{$("csv").value=await f.text();name=f.name;$("status").textContent="";resetReport();}catch(err){$("status").textContent=err.message;}});
$("demo").onclick=()=>{$("csv").value=__DEMO__;$("cutoff").value="2.2";$("duration").value="";$("reference").value="10";$("initial").value="100";$("minq").value="5";$("mint").value="30";name="synthetic-example.csv";$("file").value="";$("status").textContent="";resetReport();};
$("csv").addEventListener("input",()=>{name="pasted-data.csv";$("file").value="";resetReport();});
for(const field of ["cutoff","duration","reference","initial","passpct","partialpct","minq","mint"]){$(field).addEventListener("input",resetReport);}
const value=id=>$(id).value===""?null:Number($(id).value);
$("form").addEventListener("submit",async e=>{e.preventDefault();resetReport();$("status").textContent="Analyzing…";$("run").disabled=true;try{
const limits={};if(value("minq")!==null)limits.min_delivered_mah=value("minq");if(value("mint")!==null)limits.min_duration_s=value("mint")*60;
const res=await fetch("/analyze",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({name,csv:$("csv").value,cutoff_v:value("cutoff"),max_duration_s:value("duration")===null?null:value("duration")*60,reference_mah:value("reference"),initial_soc_pct:value("initial"),capacity_pass_pct:value("passpct"),capacity_partial_pct:value("partialpct"),limits:Object.keys(limits).length?limits:null})});
const data=await res.json();if(!res.ok)throw Error(data.error||"Analysis failed");report=data;$("preview").srcdoc=data.html;$("preview").hidden=false;$("empty").hidden=true;$("html").disabled=false;$("json").disabled=false;$("status").textContent="";
}catch(err){$("status").textContent=err.message;}finally{$("run").disabled=false;}});
function download(value,filename,type){const u=URL.createObjectURL(new Blob([value],{type}));const a=document.createElement("a");a.href=u;a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);}
$("html").onclick=()=>{if(report)download(report.html,"openbench-report.html","text/html");};$("json").onclick=()=>{if(report)download(JSON.stringify(report.summary,null,2),"openbench-result.json","application/json");};
</script></body></html>""".replace("__DEMO__",json.dumps(DEMO))

def process(payload):
    if not isinstance(payload,dict) or not isinstance(payload.get("csv"),str):
        raise ValueError("CSV text is required.")
    name=payload.get("name","dataset.csv")
    if not isinstance(name,str) or len(name)>250:
        raise ValueError("Invalid dataset name.")
    options=[]
    for key in ("cutoff_v","max_duration_s","reference_mah","initial_soc_pct","capacity_pass_pct","capacity_partial_pct"):
        v=payload.get(key, {"capacity_pass_pct":75,"capacity_partial_pct":50}.get(key))
        if v is not None and (isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v)):
            raise ValueError(f"Invalid {key}.")
        options.append(v)
    result,points=analyze(read_csv(payload["csv"]),*options)
    limits=payload.get("limits")
    verdict=evaluate(result,limits) if limits is not None else None
    return {"summary":{"dataset":name,**asdict(result),"acceptance":verdict},"html":render(name,result,points,verdict,*options[:2])}

class Handler(BaseHTTPRequestHandler):
    def _send(self,code,body,ctype="application/json"):
        body=body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type",ctype+"; charset=utf-8")
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("Content-Security-Policy","default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-src 'self' about:; img-src data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)
    def _host_ok(self):
        return self.headers.get("Host","") in {f"127.0.0.1:{self.server.server_port}",f"localhost:{self.server.server_port}"}
    def do_GET(self):
        if not self._host_ok():
            self._send(403,'{"error":"Invalid host"}');return
        if self.path=="/":
            self._send(200,PAGE,"text/html")
        else:
            self._send(404,'{"error":"Not found"}')
    def do_POST(self):
        origin=self.headers.get("Origin")
        allowed={f"http://127.0.0.1:{self.server.server_port}",f"http://localhost:{self.server.server_port}"}
        if not self._host_ok() or (origin is not None and origin not in allowed):
            self._send(403,'{"error":"Invalid origin"}');return
        if self.path!="/analyze":
            self._send(404,'{"error":"Not found"}');return
        if self.headers.get("Content-Type")!="application/json":
            self._send(415,'{"error":"JSON required"}');return
        try:
            length=int(self.headers.get("Content-Length","0"))
            if not 0<length<=MAX_BODY:
                self._send(413,'{"error":"Request too large or empty"}');return
            response=process(json.loads(self.rfile.read(length)))
            self._send(200,json.dumps(response,allow_nan=False))
        except (ValueError,OverflowError,UnicodeError) as exc:
            self._send(400,json.dumps({"error":str(exc)}))

def serve(port=8765):
    if not 1<=port<=65535:
        raise ValueError("Port must be between 1 and 65535.")
    with ThreadingHTTPServer(("127.0.0.1",port),Handler) as server:
        print(f"Open http://127.0.0.1:{port} in your browser. Ctrl+C to stop.",flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
