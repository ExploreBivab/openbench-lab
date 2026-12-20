# OpenBench Lab — Browser Report Studio
[Launch the application](https://explorebivab.github.io/openbench-lab/)

The browser app requires no installation and uses no backend or external CDN. It accepts CSV and .xlsx measurements, calculates discharge metrics and exports editable PowerPoint, HTML and CSV reports.

- [Starter kit](OpenBench_Starter_Kit.zip) — templates, sample data and reference guide.
- [Blank CSV](measurement_template.csv) • [Blank Excel](measurement_template.xlsx)
- [Reference / formulas](reference.md)
- [Sample workbook](sample_measurements.xlsx) (synthetic data, two sheets)

To run locally from a clone of the web-app branch, run `python -m http.server 8000` from the repository root and visit http://localhost:8000/web/. The original Python toolkit remains independently usable on main.

The browser dependencies and licensing notices are in vendor.mjs and THIRD_PARTY_LICENSES.txt. No measurement data is sent to a backend. The browser toolkit supports up to 6 datasets, 50,000 measurement rows per dataset and 10 MB per file; use .xlsx, not legacy .xls. Formula cells require cached values. Read the reference before interpreting the results; supplied reference-capacity percentage is not remaining SOC. Estimated final SOC requires known initial SOC and a comparable reference capacity. Voltage displays use three decimal places, without rounding the calculation inputs.

Feedback: https://github.com/ExploreBivab/openbench-lab/issues
