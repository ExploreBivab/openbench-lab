"""Portable, static HTML reports (no browser network requests)."""
from html import escape
from dataclasses import asdict
from .core import Result, Sample

def chart(points: list[Sample], field: str, label: str, color: str) -> str:
    w,h=720,260
    left,right,top,bottom=72,700,18,218
    start=points[0].time_s
    duration=max(points[-1].time_s-start,1e-9)
    values=[getattr(p,field) for p in points]
    lo=0.0; hi=max(max(values)*1.08,1e-9)
    def xy(p): return (left+(p.time_s-start)/duration*(right-left),bottom-(getattr(p,field)-lo)/(hi-lo)*(bottom-top))
    line=" ".join(f"{x:.3f},{y:.3f}" for x,y in map(xy,points))
    ticks=[]
    for j in range(5):
        y=bottom-(bottom-top)*j/4
        x=left+(right-left)*j/4
        ticks.append(f'<path d="M{left} {y}H{right}" stroke="#cbd5e1"/><text x="{left-8}" y="{y+4}" text-anchor="end">{hi*j/4:.3f}</text><text x="{x}" y="{bottom+22}" text-anchor="middle">{(points[-1].time_s-start)*j/240:.3g}</text>')
    return f'<svg role="img" aria-label="{escape(label)} versus elapsed minutes" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg"><g fill="#475569" font-size="12">{"".join(ticks)}<text x="386" y="255" text-anchor="middle">Elapsed time (min)</text></g><polyline points="{line}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/><circle cx="{xy(points[-1])[0]:.3f}" cy="{xy(points[-1])[1]:.3f}" r="4" fill="{color}"/></svg>'

def render(name: str, result: Result, points: list[Sample], verdict=None, cutoff_v=None, max_duration_s=None) -> str:
    r=result
    cards=[("Delivered capacity",f"{r.delivered_mah:.4g} mAh"),("Delivered energy",f"{r.delivered_mwh:.4g} mWh"),("Elapsed duration",f"{r.duration_s/60:.3g} min"),("End voltage",f"{r.end_voltage_v:.3f} V")]
    cards.append(("Delivered reference capacity",f"{r.reference_capacity_delivered_pct:.2f}%" if r.reference_capacity_delivered_pct is not None else "N/A"))
    cards.append(("Capacity grade",r.capacity_grade))
    cards.append(("Estimated final SOC", f"{r.estimated_final_soc_pct:.2f}%" if r.estimated_final_soc_pct is not None else "N/A"))
    cards_html="".join(f'<article class="{"soc" if a in ("Estimated final SOC","Delivered reference capacity","Capacity grade") else ""}"><small>{a}</small><strong>{b}</strong></article>' for a,b in cards)
    rows="".join(f"<tr><th>{escape(k.replace('_',' '))}</th><td>{escape(str(round(v,6) if isinstance(v,float) else v if v is not None else 'Not supplied'))}</td></tr>" for k,v in asdict(r).items())
    checks=""
    if verdict is not None:
        checks="<h2>Acceptance checks</h2><p><b>"+("PASS" if verdict["passed"] else "FAIL")+"</b></p><table>"+ "".join(f'<tr><th>{escape(c["metric"])}</th><td>{c["actual"]:.6g} ≥ {c["limit"]:.6g}</td><td>{"PASS" if c["passed"] else "FAIL"}</td></tr>' for c in verdict["checks"])+"</table>"
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>OpenBench Lab report</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#edf2f7;color:#172b43;font:16px system-ui}}main{{max-width:1000px;margin:auto;padding:24px}}header{{padding:24px 0;border-bottom:1px solid #bfcbd8}}small{{color:#526579}}h1{{font-size:clamp(26px,5vw,40px);margin:7px 0}}h2{{font-size:20px;margin:0 0 12px}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:20px 0}}article,section{{background:white;border:1px solid #d7e0ea;border-radius:12px;padding:20px;margin-bottom:14px}}article.soc{{background:#e0f5f1;border-color:#65bcb3}}article strong{{display:block;font-size:25px;margin-top:8px}}svg{{width:100%;height:auto}}table{{border-collapse:collapse;width:100%;overflow-wrap:anywhere}}td,th{{text-align:left;padding:9px;border-bottom:1px solid #e1e7ef}}th{{font-weight:500}}.note{{color:#526579;font-size:14px}}@media print{{body{{background:white}}section{{break-inside:avoid}}}}
</style><main><header><small>OPENBENCH LAB / DISCHARGE ANALYSIS</small><h1>{escape(name)}</h1><p>End condition: {escape(r.end_reason.replace('_',' '))} · {r.samples} plotted samples</p></header><div class="grid">{cards_html}</div>
<section><h2>Loaded voltage (V)</h2>{chart(points,'voltage_v','Loaded voltage','#1768a7')}</section>
<section><h2>Discharge current (mA)</h2>{chart(points,'current_ma','Discharge current','#087c72')}</section>
<section><h2>Measurements</h2><table><tr><th>Configured cutoff voltage (V)</th><td>{cutoff_v if cutoff_v is not None else 'Not supplied'}</td></tr><tr><th>Configured duration limit (s)</th><td>{max_duration_s if max_duration_s is not None else 'Not supplied'}</td></tr>{rows}</table>{checks}<p class="note">Capacity screening: PASS at ≥{r.capacity_pass_pct:g}%, partial at ≥{r.capacity_partial_pct:g}% below pass, not acceptable below partial; N/A without reference. Grade is illustrative, separate from other checks. Compare only matched test conditions. Capacity and energy are numerical integrations over the observed interval. Threshold crossings are linearly interpolated. Estimated final SOC = initial SOC − 100 × delivered mAh / reference mAh; only shown with explicit initial SOC and reference capacity. N/A if either is missing or inputs are inconsistent. It is not a validated battery-management-system estimate. This report does not certify battery safety or quality.</p></section></main></html>"""

def comparison(records) -> str:
    """Shared-axis plots for the analyzed intervals; all endpoints remain visible."""
    palette=("#1768a7","#087c72","#b15d12","#8557ab","#ce4558","#59667b")
    def plot(field, label):
        max_time=max((pts[-1].time_s-pts[0].time_s for _,_,_,pts,_ in records),default=0) or 1
        max_val=max((getattr(p,field) for _,_,_,pts,_ in records for p in pts),default=0)*1.05 or 1
        x0,x1,y0,y1=68,700,20,220
        items=[]
        for j in range(5):
            x=x0+(x1-x0)*j/4;y=y1-(y1-y0)*j/4
            items.append(f'<path d="M{x0} {y}H{x1}" stroke="#d5dfe8"/><text x="{x0-8}" y="{y+4}" text-anchor="end">{max_val*j/4:.3f}</text><text x="{x}" y="242" text-anchor="middle">{max_time*j/240:.3g}</text>')
        for i,(_,_,_,pts,_) in enumerate(records):
            coords=[(x0+(p.time_s-pts[0].time_s)/max_time*(x1-x0),y1-getattr(p,field)/max_val*(y1-y0)) for p in pts]
            poly=" ".join(f"{x:.3f},{y:.3f}" for x,y in coords)
            color=palette[i%len(palette)]
            dash="" if i<len(palette) else ' stroke-dasharray="5 4"'
            items.append(f'<polyline points="{poly}" fill="none" stroke="{color}" stroke-width="2.5"{dash}/><circle cx="{coords[-1][0]:.3f}" cy="{coords[-1][1]:.3f}" r="3.6" fill="{color}"/>')
        return f'<svg role="img" aria-label="{escape(label)} versus time" viewBox="0 0 720 270"><g fill="#475569" font-size="12">{"".join(items)}<text x="384" y="264" text-anchor="middle">Elapsed time (min)</text></g></svg>'
    legend="".join(f'<span><i style="background:{palette[i%len(palette)]}"></i>{escape(name)}</span>' for i,(_,name,_,_,_) in enumerate(records))
    # Links are intentionally absent: dataset stems can contain URL delimiters.
    rows="".join(f'<tr><th>{escape(name)}</th><td>{r.duration_s/60:.3f}</td><td>{r.delivered_mah:.4f}</td><td>{r.delivered_mwh:.4f}</td><td>{r.end_voltage_v:.3f}</td><td>{format(r.estimated_final_soc_pct,".2f")+"%" if r.estimated_final_soc_pct is not None else "N/A"}</td><td>{format(r.reference_capacity_delivered_pct,".2f")+"%" if r.reference_capacity_delivered_pct is not None else "N/A"}</td><td>{escape(r.capacity_grade)}</td><td>{escape(r.end_reason)}</td><td>{"Not set" if v is None else "PASS" if v["passed"] else "FAIL"}</td></tr>' for _,name,r,_,v in records)
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>OpenBench Lab — comparison</title>
<style>*{{box-sizing:border-box}}body{{margin:0;background:#edf2f7;color:#172b43;font:16px system-ui}}main{{max-width:1030px;margin:auto;padding:24px}}header{{border-bottom:1px solid #bbcbd7;margin-bottom:20px}}small,p{{color:#526579}}h1{{font-size:clamp(26px,5vw,40px);margin:8px 0}}h2{{font-size:20px;margin:0 0 12px}}section{{background:white;border:1px solid #d7e0ea;border-radius:13px;padding:20px;margin-bottom:14px}}svg{{width:100%;height:auto}}.legend{{display:flex;gap:16px;flex-wrap:wrap;font-size:13px;margin:12px 0 20px}}i{{display:inline-block;width:10px;height:10px;border-radius:100%;margin-right:6px}}table{{border-collapse:collapse;width:100%;font-size:13px}}td,th{{text-align:left;padding:9px;border-bottom:1px solid #e1e7ef}}.scroll{{overflow-x:auto}}@media print{{section{{break-inside:avoid}}}}</style>
<main><header><small>OPENBENCH LAB / COMPARISON</small><h1>Discharge comparison</h1><p>{len(records)} datasets · common elapsed-time axes</p></header><div class="legend">{legend}</div><section><h2>Loaded voltage (V)</h2>{plot("voltage_v","Loaded voltage")}</section><section><h2>Discharge current (mA)</h2>{plot("current_ma","Discharge current")}</section>
<section><h2>Analysis summary</h2><div class="scroll"><table><thead><tr><th>Dataset</th><th>Duration (min)</th><th>Capacity (mAh)</th><th>Energy (mWh)</th><th>End voltage (V)</th><th>Estimated final SOC</th><th>Delivered reference %</th><th>Capacity grade</th><th>End condition</th><th>Acceptance</th></tr></thead><tbody>{rows}</tbody></table></div><p>Compare only equivalent test conditions. An endpoint at end of data does not imply complete discharge. Estimated final SOC uses explicit initial SOC and supplied reference capacity, not a validated model. No ranking or battery safety claim is inferred.</p></section></main></html>"""
