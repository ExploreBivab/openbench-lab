# OpenBench Lab — Browser Studio

[Launch live app](https://explorebivab.github.io/openbench-lab/) · [Reference guide and formulas](https://explorebivab.github.io/openbench-lab/web/reference.html) · [Starter kit](web/OpenBench_Starter_Kit.zip)

The maintained browser source and documentation are in [web/](web/README.md). No installation, account, backend, or external runtime CDN is required. Upload CSV or Excel (.xlsx), confirm columns and units, configure the test, then download editable PowerPoint, HTML, or CSV reports.

Voltage displays use three decimal places; calculations retain measurement precision. Estimated final SOC requires known initial SOC and comparable reference capacity, and is unavailable when these are unknown or inconsistent. Read the reference before interpreting results. This is not a validated SOC model or safety qualification.

For local browser use, run `python -m http.server 8000` from the repository root and open http://localhost:8000/web/. Dependencies and license notices are in `web/THIRD_PARTY_LICENSES.txt`.

## Capacity-based screening and SOC interpretation

**Delivered capacity (%) = 100 × integrated discharge (mAh) / comparable reference capacity (mAh).** Higher means more charge delivered during the observed test, not more remaining. The default illustrative screening bands are PASS ≥75%, PARTIALLY ACCEPTABLE ≥50% and <75%, NOT ACCEPTABLE <50%. Select a stricter 80% pass threshold if required by your approved test procedure. Grade is N/A without reference capacity. These are configurable screening bands, not universal battery standards or safety qualification. Always match load, cutoff, temperature and test duration; an incomplete log gives only observed delivery.

**Estimated final SOC (%) = known initial SOC − delivered capacity (%).** SOC describes remaining charge, not delivered capacity or health. Example: with 10 mAh reference, 100% initial SOC and 8 mAh delivered, delivery is 80% (PASS at 75% or 80%) and estimated remaining SOC is 20%. A fully discharged battery at the specified endpoint can perform well despite low final SOC. A higher final SOC is preferable only when a specified reserve is the objective. Without known initial SOC or with inconsistent inputs, SOC is N/A. Reference capacity should reflect usable capacity under matching conditions; a datasheet rating alone does not validate SOC. SOH is present full-charge capacity divided by rated capacity, not estimated here.

Additional capacity/time acceptance checks remain separate; a capacity grade does not override failed checks. Use unrounded values for grading and 3 decimal places for displayed voltage.
