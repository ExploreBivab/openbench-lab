# OpenBench Lab

A dependency-free, offline electronics validation toolkit for battery discharge data.

OpenBench Lab turns raw measurement CSVs into traceable capacity and energy calculations, acceptance checks, interactive local analysis, and portable reports. It is intended for lab engineers, hardware students, and validation teams that need repeatable results without a spreadsheet macro or cloud service.

> **Status:** v0.1.0 initial release candidate. The included measurements are synthetic; no claim of real-world accuracy, hardware compatibility or user adoption is made. Please validate against independently measured reference data before using for decisions.

## Use OpenBench directly in your browser

**[Launch OpenBench Report Studio — no installation required](https://explorebivab.github.io/openbench-lab/)**

No need to clone this repository, install Python, create an account, or send measurements to a server. Upload CSV/Excel (.xlsx), select your measurement columns and units, enter optional battery test criteria, analyze, then download an editable PowerPoint, HTML report, or CSV summary.

- [Download the starter kit (ZIP)](https://explorebivab.github.io/openbench-lab/web/OpenBench_Starter_Kit.zip): blank CSV and Excel templates, synthetic sample measurements and a reference explaining formulas and terminology.
- [Blank CSV template](https://explorebivab.github.io/openbench-lab/web/measurement_template.csv) | [Blank Excel template](https://explorebivab.github.io/openbench-lab/web/measurement_template.xlsx)
- [Read the reference guide](https://explorebivab.github.io/openbench-lab/web/reference.html).
- [Browse browser application source in the web/ folder](https://github.com/ExploreBivab/openbench-lab/tree/web-app/web).

Use the **web-app** branch for the browser interface, or the **main** branch for the offline Python toolkit and CLI below. Both are open source. Independent validation remains necessary; sample data are synthetic.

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
| Reference capacity | Optional; reports delivered percentage of supplied reference, not remaining SOC |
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

Other supported keys: `min_delivered_mwh`, `min_end_voltage_v`. Limits are inclusive minima (with a floating-point equality tolerance of 1e-12, not a measurement uncertainty allowance). A run with no limits has no pass/fail judgement. Use thresholds justified by your own test specification, not the illustrative thresholds above.

## Development and contribution

```sh
python -m unittest discover -s tests -v
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [roadmap](docs/roadmap.md). Issues and independently reproducible datasets are welcome if you have the right to publish them. Never submit proprietary measurements, customer details, secrets or employer IP.

## License and authorship

MIT. This initial implementation was prepared with AI assistance for human review and maintenance. Contributions should be reviewed and tested by their authors. No association with OpenAI, instrument manufacturers, or battery vendors is implied.
