# OpenBench Lab — Browser Studio

[Launch live app](https://explorebivab.github.io/openbench-lab/) · [Reference guide and formulas](https://explorebivab.github.io/openbench-lab/web/reference.html) · [Starter kit](web/OpenBench_Starter_Kit.zip)

The maintained browser source and documentation are in [web/](web/README.md). No installation, account, backend, or external runtime CDN is required. Upload CSV or Excel (.xlsx), confirm columns and units, configure the test, then download editable PowerPoint, HTML, or CSV reports.

Voltage displays use three decimal places; calculations retain measurement precision. Estimated final SOC requires known initial SOC and comparable reference capacity, and is unavailable when these are unknown or inconsistent. Read the reference before interpreting results. This is not a validated SOC model or safety qualification.

For local browser use, run `python -m http.server 8000` from the repository root and open http://localhost:8000/web/. Dependencies and license notices are in `web/THIRD_PARTY_LICENSES.txt`.
