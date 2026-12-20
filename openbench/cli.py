"""Command line interface for automated lab and CI workflows."""
import argparse
import csv
import json
from dataclasses import asdict
from pathlib import Path
import sys
from . import __version__
from .core import read_csv, analyze, evaluate
from .report import render, comparison

def main(argv=None):
    p=argparse.ArgumentParser(prog="openbench",description="Analyze battery discharge CSVs without cloud services.")
    p.add_argument("--version",action="version",version=__version__)
    sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("analyze",help="Analyze one or more datasets and generate reports")
    a.add_argument("csv",nargs="+",type=Path)
    a.add_argument("--cutoff-v",type=float)
    a.add_argument("--max-duration-s",type=float)
    a.add_argument("--reference-mah",type=float)
    a.add_argument("--initial-soc-pct",type=float,help="Known starting SOC (0–100); requires reference capacity")
    a.add_argument("--capacity-pass-pct",type=float,default=75,help="Illustrative delivery pass threshold; use approved procedure")
    a.add_argument("--capacity-partial-pct",type=float,default=50,help="Illustrative partial acceptance threshold")
    a.add_argument("--limits",type=Path,help="Acceptance limit JSON")
    a.add_argument("--out",type=Path,default=Path("results"))
    serve=sub.add_parser("serve",help="Start the offline local dashboard")
    serve.add_argument("--port",type=int,default=8765)
    args=p.parse_args(argv)
    if args.cmd=="serve":
        from .web import serve as run
        try: run(args.port)
        except (OSError,ValueError) as exc:
            print(f"openbench: {exc}",file=sys.stderr); return 1
        return 0
    try:
        limits=json.loads(args.limits.read_text(encoding="utf-8")) if args.limits else None
        records=[]
        for i,path in enumerate(args.csv,1):
            result,points=analyze(read_csv(path.read_text(encoding="utf-8")),args.cutoff_v,args.max_duration_s,args.reference_mah,args.initial_soc_pct,args.capacity_pass_pct,args.capacity_partial_pct)
            verdict=evaluate(result,limits) if limits is not None else None
            records.append((f"{i:02d}_{path.stem}",path.name,result,points,verdict))
        args.out.mkdir(parents=True,exist_ok=True)
        combined=[]
        for ident,name,result,points,verdict in records:
            summary={"dataset":name,**asdict(result),"acceptance":verdict}
            combined.append(summary)
            (args.out/f"{ident}.html").write_text(render(name,result,points,verdict,args.cutoff_v,args.max_duration_s),encoding="utf-8")
            (args.out/f"{ident}.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n",encoding="utf-8")
        with (args.out/"comparison.csv").open("w",newline="",encoding="utf-8") as f:
            fields=["dataset",*asdict(records[0][2]),"acceptance_passed"]
            writer=csv.DictWriter(f,fieldnames=fields)
            writer.writeheader()
            for row in combined:
                sanitized=dict(row)
                verdict=sanitized.pop("acceptance")
                sanitized["dataset"]=("'"+sanitized["dataset"] if sanitized["dataset"].startswith(("=","+","-","@","\t","\r")) else sanitized["dataset"])
                writer.writerow({**sanitized,"acceptance_passed":verdict["passed"] if verdict else ""})
        (args.out/"comparison.html").write_text(comparison(records),encoding="utf-8")
        print(json.dumps(combined,indent=2,allow_nan=False))
        return 2 if any(r[4] is not None and not r[4]["passed"] for r in records) else 0
    except (ValueError,OSError,OverflowError,csv.Error) as exc:
        print(f"openbench: {exc}",file=sys.stderr)
        return 1
