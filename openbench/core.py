"""Pure, dependency-free battery discharge analysis.

Current is positive for discharge; no absolute SOC is inferred from voltage.
All integrations are trapezoidal across observed or interpolated endpoints.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
import csv
import io
import math

@dataclass(frozen=True)
class Sample:
    time_s: float
    voltage_v: float
    current_ma: float

@dataclass(frozen=True)
class Result:
    duration_s: float
    samples: int
    start_voltage_v: float
    end_voltage_v: float
    min_voltage_v: float
    mean_current_ma: float
    delivered_mah: float
    delivered_mwh: float
    cutoff_reached: bool
    end_reason: str
    reference_capacity_mah: float | None
    reference_capacity_delivered_pct: float | None
    initial_soc_pct: float | None = None
    estimated_final_soc_pct: float | None = None
    capacity_grade: str = "NOT EVALUATED"
    capacity_pass_pct: float = 75.0
    capacity_partial_pct: float = 50.0

def read_csv(content: str) -> list[Sample]:
    reader = csv.DictReader(io.StringIO(content.lstrip("\ufeff"), newline=""))
    required = {"time_s", "voltage_v", "current_ma"}
    if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames) or not required.issubset(reader.fieldnames):
        raise ValueError("CSV requires unique time_s, voltage_v, current_ma headers.")
    out = []
    for i, row in enumerate(reader, 2):
        try:
            if None in row:
                raise ValueError()
            t, v, c = (float(row[k]) for k in ("time_s", "voltage_v", "current_ma"))
            if not all(math.isfinite(x) and x >= 0 for x in (t, v, c)):
                raise ValueError()
            if out and t <= out[-1].time_s:
                raise ValueError()
        except (ValueError, TypeError, KeyError) as exc:
            raise ValueError(f"Invalid row {i}: values must be finite, nonnegative and time strictly increasing.") from exc
        out.append(Sample(t, v, c))
    if len(out) < 2:
        raise ValueError("At least two samples are required.")
    return out

def _positive(value: float | None, name: str) -> None:
    if value is not None and (not math.isfinite(value) or value <= 0):
        raise ValueError(f"{name} must be finite and positive.")

def _interp(a: Sample, b: Sample, f: float) -> Sample:
    return Sample(*(x + (y-x)*f for x,y in zip((a.time_s,a.voltage_v,a.current_ma),(b.time_s,b.voltage_v,b.current_ma))))

def analyze(samples: list[Sample], cutoff_v: float | None = None,
            max_duration_s: float | None = None, reference_mah: float | None = None, initial_soc_pct: float | None = None, capacity_pass_pct: float = 75.0, capacity_partial_pct: float = 50.0) -> tuple[Result, list[Sample]]:
    for value, name in ((cutoff_v,"cutoff_v"),(max_duration_s,"max_duration_s"),(reference_mah,"reference_mah")):
        _positive(value, name)
    if initial_soc_pct is not None and (isinstance(initial_soc_pct, bool) or not math.isfinite(initial_soc_pct) or not 0 <= initial_soc_pct <= 100):
        raise ValueError("Initial SOC must be between 0 and 100 percent.")
    if initial_soc_pct is not None and reference_mah is None:
        raise ValueError("Reference capacity is required with initial SOC.")
    if not all(isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) for x in (capacity_pass_pct,capacity_partial_pct)) or not 0 <= capacity_partial_pct < capacity_pass_pct <= 100:
        raise ValueError("Capacity thresholds require 0 <= partial < pass <= 100.")
    if len(samples) < 2:
        raise ValueError("At least two samples are required.")
    for i, s in enumerate(samples):
        if not all(math.isfinite(x) and x >= 0 for x in (s.time_s,s.voltage_v,s.current_ma)) or (i and s.time_s <= samples[i-1].time_s):
            raise ValueError("Invalid sample sequence.")
    first = samples[0]
    points = [first]
    reason = "end_of_data"
    if cutoff_v is not None and first.voltage_v <= cutoff_v:
        reason = "voltage_cutoff"
    else:
        for a,b in zip(samples,samples[1:]):
            events = []
            if cutoff_v is not None and a.voltage_v > cutoff_v >= b.voltage_v:
                events.append(((a.voltage_v-cutoff_v)/(a.voltage_v-b.voltage_v), 0, "voltage_cutoff"))
            if max_duration_s is not None and a.time_s < first.time_s+max_duration_s <= b.time_s:
                events.append(((first.time_s+max_duration_s-a.time_s)/(b.time_s-a.time_s), 1, "duration_limit"))
            if events:
                f, _, reason = min(events)
                points.append(_interp(a,b,f))
                break
            points.append(b)
    dur = points[-1].time_s-first.time_s
    q = math.fsum((b.time_s-a.time_s)*(a.current_ma+b.current_ma)/7200 for a,b in zip(points,points[1:]))
    e = math.fsum((b.time_s-a.time_s)*(a.current_ma*a.voltage_v+b.current_ma*b.voltage_v)/7200 for a,b in zip(points,points[1:]))
    delivered_pct = q/reference_mah*100 if reference_mah else None
    remaining = initial_soc_pct-delivered_pct if initial_soc_pct is not None else None
    if remaining is not None and remaining < -1e-9:
        remaining = None  # inconsistent supplied capacity/initial SOC; do not manufacture a physical estimate
    elif remaining is not None:
        remaining = max(0.0, remaining)
    r = Result(dur,len(points),first.voltage_v,points[-1].voltage_v,min(p.voltage_v for p in points),
               q*3600/dur if dur else 0.0,q,e,reason=="voltage_cutoff",reason,reference_mah,
               delivered_pct,initial_soc_pct,remaining,capacity_grade(delivered_pct,capacity_pass_pct,capacity_partial_pct),capacity_pass_pct,capacity_partial_pct)
    if any(isinstance(v,float) and not math.isfinite(v) for v in asdict(r).values()):
        raise ValueError("Numeric overflow in analysis.")
    return r, points

def capacity_grade(pct, pass_pct=75.0, partial_pct=50.0):
    if pct is None: return "NOT EVALUATED"
    if pct >= pass_pct or math.isclose(pct,pass_pct,rel_tol=1e-12,abs_tol=1e-12): return "PASS"
    if pct >= partial_pct or math.isclose(pct,partial_pct,rel_tol=1e-12,abs_tol=1e-12): return "PARTIALLY ACCEPTABLE"
    return "NOT ACCEPTABLE"

def evaluate(result: Result, limits: dict) -> dict:
    """Evaluate only explicit metrics. No missing data is treated as passing."""
    allowed = {"min_delivered_mah": ("delivered_mah", ">="),
               "min_delivered_mwh": ("delivered_mwh", ">="),
               "min_duration_s": ("duration_s", ">="),
               "min_end_voltage_v": ("end_voltage_v", ">=")}
    if not isinstance(limits, dict) or not limits:
        raise ValueError("Limits must be a nonempty JSON object.")
    checks = []
    for key, bound in limits.items():
        if key not in allowed or isinstance(bound,bool) or not isinstance(bound,(int,float)) or not math.isfinite(bound) or bound < 0:
            raise ValueError(f"Invalid limit: {key}")
        metric, op = allowed[key]
        actual = getattr(result,metric)
        checks.append({"metric":metric,"operator":op,"limit":bound,"actual":actual,"passed":actual>=bound or math.isclose(actual,bound,rel_tol=1e-12,abs_tol=1e-12)})
    return {"passed":all(c["passed"] for c in checks),"checks":checks}
