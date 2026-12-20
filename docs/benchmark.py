"""Independent rational arithmetic reference and parity check; not MATLAB execution."""
from fractions import Fraction as F
from pathlib import Path
import csv, json, subprocess, sys
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent))
from openbench.core import analyze,read_csv
js=json.loads(subprocess.check_output(['node',str(base/'benchmark.mjs')],text=True))
for id in ('a','b'):
    path=base.parent/'web'/f'sample_cell_{id}.csv'
    with path.open() as f:
        rows=[tuple(map(F,r)) for r in list(csv.reader(f))[1:]]
    # Exact rational endpoint calculated independently.
    k=next(j for j,r in enumerate(rows) if r[1]<=F('2.2'))
    a,b=rows[k-1:k+1]
    f=(a[1]-F('2.2'))/(a[1]-b[1])
    points=rows[:k]+[tuple(x+f*(y-x) for x,y in zip(a,b))]
    expected=[]
    for j,(t,v,i) in enumerate(points):
        q=sum((b[0]-a[0])*(a[2]+b[2])/7200 for a,b in zip(points[:j],points[1:j+1]))
        e=sum((b[0]-a[0])*(a[1]*a[2]+b[1]*b[2])/7200 for a,b in zip(points[:j],points[1:j+1]))
        expected.append([float(x) for x in (t-points[0][0],v,i,q,e,q*100/9,100-q*100/9)])
    assert len(expected)==len(js[id])
    error=max(abs(x-y) for a,b in zip(expected,js[id]) for x,y in zip(a,b))
    assert error<=1e-9
    py,_=analyze(read_csv(path.read_text()),2.2,None,9,100)
    pyerr=max(abs(a-b) for a,b in zip([py.duration_s,py.end_voltage_v,py.delivered_mah,py.delivered_mwh,py.reference_capacity_delivered_pct,py.estimated_final_soc_pct],[expected[-1][i] for i in (0,1,3,4,5,6)]))
    assert pyerr<=1e-9
    with (base/f'benchmark_expected_{id}.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow('elapsed_s voltage_v current_ma capacity_mah energy_mwh delivered_pct soc_pct'.split());w.writerows(expected)
    print(id,len(expected), 'JS max error',error,'Python final max error',pyerr,'final',expected[-1])
