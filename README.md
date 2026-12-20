# OpenBench Lab

**[▶ LAUNCH LIVE WEB APP](https://explorebivab.github.io/openbench-lab/)** · **[READ REFERENCE GUIDE](https://explorebivab.github.io/openbench-lab/web/reference.html)** · **[WEBSITE SOURCE](https://github.com/ExploreBivab/openbench-lab/tree/main/web)**

Open-source battery discharge analysis and reporting for engineers, researchers and students. Use the browser studio or the dependency-free offline Python toolkit.

OpenBench Lab turns raw measurement CSVs into traceable capacity and energy calculations, acceptance checks, interactive local analysis, and portable reports. It is intended for lab engineers, hardware students, and validation teams that need repeatable results without a spreadsheet macro or cloud service.

> **Status:** v0.3.0 release candidate. The included measurements are synthetic; no claim of real-world accuracy, hardware compatibility or user adoption is made. Please validate against independently measured reference data before using for decisions.

## Browser workflow — free, no installation

| [📖 Reference guide & formulas](https://explorebivab.github.io/openbench-lab/web/reference.html) | [⬇ Download starter kit](https://explorebivab.github.io/openbench-lab/web/OpenBench_Starter_Kit.zip) | [💻 Browse website source](https://github.com/ExploreBivab/openbench-lab/tree/main/web) |
| --- | --- | --- |
| Understand settings, units and calculations | Blank CSV/Excel templates and sample data | All browser code in the default main branch |

No need to clone this repository, install Python, create an account, or send measurements to a server. Upload CSV/Excel (.xlsx), select your measurement columns and units, enter optional battery test criteria, analyze, then download an editable PowerPoint, Excel workbook, HTML report, or CSV summary or analyzed point-by-point trace.

**Individual downloads:** [Blank CSV](https://explorebivab.github.io/openbench-lab/web/measurement_template.csv) · [Blank Excel](https://explorebivab.github.io/openbench-lab/web/measurement_template.xlsx) · [Sample workbook](https://explorebivab.github.io/openbench-lab/web/sample_measurements.xlsx).

The default branch `main` contains both the offline Python toolkit and browser application in [`web/`](https://github.com/ExploreBivab/openbench-lab/tree/main/web). You do not need to change branches to launch the live app. Both are open source. Independent validation remains necessary; sample data are synthetic.

## Numerical benchmark and supported batteries

[Read the reproducible MATLAB-compatible benchmark](docs/benchmark.md). Independent exact-arithmetic comparison passed for the browser and Python engines. Native MATLAB R2025b Update 7 also passed both point-by-point tests using cumtrapz (maximum absolute error 4.55e-13; tolerance 1e-9). [Verified MATLAB CI log](https://github.com/ExploreBivab/openbench-lab/actions/runs/50654695335/job/156303841200#step:4:7). Supports measured discharge logs from any cell or pack chemistry/form factor with suitable measurement conditions; not a universal SOC model.

## Estimated final SOC and precision

Enter reference capacity from the datasheet (matching test conditions) and a known initial SOC. Estimated final SOC = initial SOC − 100 × delivered mAh / reference mAh. If either is unknown or the delivered charge exceeds the supplied initial available capacity, the estimate is unavailable. This is a simple coulomb-counting estimate, not a validated SOC model. Voltage displays use three decimal places; original precision is retained for calculations.

## Capacity-based screening and SOC interpretation

**Delivered capacity (%) = 100 × integrated discharge (mAh) / comparable reference capacity (mAh).** Higher means more charge delivered during the observed test, not more remaining. The default illustrative screening bands are PASS ≥75%, PARTIALLY ACCEPTABLE ≥50% and <75%, NOT ACCEPTABLE <50%. Select a stricter 80% pass threshold if required by your approved test procedure. Grade is N/A without reference capacity. These are configurable screening bands, not universal battery standards or safety qualification. Always match load, cutoff, temperature and test duration; an incomplete log gives only observed delivery.

**Estimated final SOC (%) = known initial SOC − delivered capacity (%).** SOC describes remaining charge, not delivered capacity or health. Example: with 10 mAh reference, 100% initial SOC and 8 mAh delivered, delivery is 80% (PASS at 75% or 80%) and estimated remaining SOC is 20%. A fully discharged battery at the specified endpoint can perform well despite low final SOC. A higher final SOC is preferable only when a specified reserve is the objective. Without known initial SOC or with inconsistent inputs, SOC is N/A. Reference capacity should reflect usable capacity under matching conditions; a datasheet rating alone does not validate SOC. SOH is present full-charge capacity divided by rated capacity, not estimated here.

Additional capacity/time acceptance checks remain separate; a capacity grade does not override failed checks. Use unrounded values for grading and 3 decimal places for displayed voltage.

## Quick start — offline Python toolkit

Requires Python 3.10+ (no third-party runtime packages). Download or clone the repository, then run from its root:

```sh
python -m openbench serve
```

Open http://127.0.0.1:8765 and choose **Load synthetic example**, then **Analyze dataset**. You can import your own CSV, optionally set a voltage cutoff, duration limit, reference capacity or acceptance limits, and export HTML/JSON. All processing is local; no API key or telemetry.

For automation with multiple files:

```sh
python -m openbench analyze examples/cell_a.csv examples/cell_b.csv --cutoff-v 2.2 --limits examples/limits.json --out results
```

The synthetic example intentionally returns exit code 2 because cell B fails the illustrative limits. It still writes both reports, JSON results, `comparison.csv` and a shared-axis `comparison.html`.

Optional package install (requires Python packaging tools):

```sh
python -m pip install .
openbench --help
```

## CSV contract

```csv
time_s,voltage_v,current_ma
0,3.1,10
60,3.0,10
120,2.9,10
```

- Time in **seconds**, strictly increasing; first timestamp can be nonzero.
- Voltage in **volts**, measured under load.
- Current in **milliamps**, positive for discharge.
- All values must be finite and nonnegative. At least two samples are required. Extra named columns are ignored.
- Convert instrument exports to these units before analysis. Nothing is assumed about the cell chemistry, nominal capacity, load resistance, or instrument model.

## Features

| Feature | Behavior |
|---|---|
| Delivered charge | Trapezoidal current integration, mAh |
| Delivered energy | Trapezoidal sampled-power integration, mWh |
| Voltage cutoff | First crossing; interpolate voltage, current and time |
| Duration limit | Clip at specified elapsed seconds |
| Reference capacity | Optional; reports delivered percentage of supplied reference and, with known initial SOC, estimated final SOC |
| Acceptance criteria | Explicit threshold values, machine-readable checks |
| Multi-file comparison | Generates individual reports, a shared-axis plot and a comparison CSV |
| Local dashboard | Import/paste data, preview report, export HTML/JSON |
| Portable reports | Self-contained HTML with voltage and current plots |

See [methodology](docs/methodology.md) for formulas and limitations and [validation guide](docs/validation.md) for how to verify the method independently.

## CLI options

```sh
python -m openbench analyze --help
python -m openbench --version
```

- `--cutoff-v 2.2`: optional voltage threshold (V).
- `--max-duration-s 9600`: optional elapsed time cap (s).
- `--capacity-pass-pct 80 --capacity-partial-pct 50`: choose approved delivered-capacity thresholds.
- `--initial-soc-pct 100`: known starting SOC (0–100); only use 100 for a known full cell. Requires reference capacity.
- `--reference-mah 35`: optional user-supplied reference capacity (mAh); don't assume this value for unknown batteries.
- `--limits examples/limits.json`: optional acceptance criteria.
- `--out results`: output folder; existing same-named output files are overwritten.

Exit codes: 0 = analysis completed and any configured checks pass; 1 = invalid input or I/O error; 2 = completed, at least one check fails.

### Acceptance limits

```json
{
  "min_delivered_mah": 6.5,
  "min_duration_s": 2300
}
```

Other supported keys: `min_delivered_mwh`, `min_end_voltage_v`. Limits are inclusive minima (with a floating-point equality tolerance of 1e-12, not a measurement uncertainty allowance). A run with no additional limits has no additional pass/fail judgement; capacity screening is evaluated only with a reference capacity. Use thresholds justified by your own test specification, not the illustrative thresholds above.

## Verification

Run `python -m unittest discover -s tests -v` and `node web/test_engine.mjs` for the browser engine. The browser export includes a full-precision analyzed trace for independent checks, including cumulative capacity and estimated SOC.

## Development and contribution

```sh
python -m unittest discover -s tests -v
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [roadmap](docs/roadmap.md). Issues and independently reproducible datasets are welcome if you have the right to publish them. Never submit proprietary measurements, customer details, secrets or employer IP.

## License and authorship

Licensed under the MIT License. Contributions should be reviewed and tested before submission. See LICENSE for details.
