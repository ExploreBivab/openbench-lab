# OpenBench Lab — Browser Report Studio
[Launch the application](https://explorebivab.github.io/openbench-lab/)

The browser app requires no installation and uses no backend or external CDN. It accepts CSV and .xlsx measurements, calculates discharge metrics and exports editable PowerPoint, HTML and CSV reports.

- [Starter kit](OpenBench_Starter_Kit.zip) — templates, sample data and reference guide.
- [Blank CSV](measurement_template.csv) • [Blank Excel](measurement_template.xlsx)
- [Reference / formulas](reference.md)
- [Sample workbook](sample_measurements.xlsx) (synthetic data, two sheets)

To run locally from a clone of the main branch, run `python -m http.server 8000` from the repository root and visit http://localhost:8000/web/. The Python toolkit is also included on main.

The browser dependencies and licensing notices are in vendor.mjs and THIRD_PARTY_LICENSES.txt. No measurement data is sent to a backend. The browser toolkit supports up to 6 datasets, 50,000 measurement rows per dataset and 10 MB per file; use .xlsx, not legacy .xls. Formula cells require cached values. Read the reference before interpreting the results; supplied reference-capacity percentage is not remaining SOC. Estimated final SOC requires known initial SOC and a comparable reference capacity. Voltage displays use three decimal places, without rounding the calculation inputs.

Feedback: https://github.com/ExploreBivab/openbench-lab/issues

## Capacity-based screening and SOC interpretation

**Delivered capacity (%) = 100 × integrated discharge (mAh) / comparable reference capacity (mAh).** Higher means more charge delivered during the observed test, not more remaining. The default illustrative screening bands are PASS ≥75%, PARTIALLY ACCEPTABLE ≥50% and <75%, NOT ACCEPTABLE <50%. Select a stricter 80% pass threshold if required by your approved test procedure. Grade is N/A without reference capacity. These are configurable screening bands, not universal battery standards or safety qualification. Always match load, cutoff, temperature and test duration; an incomplete log gives only observed delivery.

**Estimated final SOC (%) = known initial SOC − delivered capacity (%).** SOC describes remaining charge, not delivered capacity or health. Example: with 10 mAh reference, 100% initial SOC and 8 mAh delivered, delivery is 80% (PASS at 75% or 80%) and estimated remaining SOC is 20%. A fully discharged battery at the specified endpoint can perform well despite low final SOC. A higher final SOC is preferable only when a specified reserve is the objective. Without known initial SOC or with inconsistent inputs, SOC is N/A. Reference capacity should reflect usable capacity under matching conditions; a datasheet rating alone does not validate SOC. SOH is present full-charge capacity divided by rated capacity, not estimated here.

Additional capacity/time acceptance checks remain separate; a capacity grade does not override failed checks. Use unrounded values for grading and 3 decimal places for displayed voltage.

The analyzed trace CSV preserves full-precision numerical points; unit suggestions must be checked before analysis.
