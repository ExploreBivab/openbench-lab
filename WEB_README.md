# OpenBench Lab — Browser Studio

A static, no-install companion to the offline Python toolkit on `main`. Open `index.html` using a local HTTP server (`python -m http.server 8000`) or the GitHub Pages site. No backend, account, or external runtime CDN is needed; selected files are processed in memory on the user's device.

## Workflow
1. Import a CSV or modern Excel `.xlsx` file (up to six datasets; 50,000 measurement rows per dataset). Select worksheet, time, voltage and current columns and units. The first nonempty row is the header. Excel formulas must have cached numeric results; legacy `.xls` is unsupported.
2. Optionally define a cutoff voltage, elapsed duration, reference capacity or acceptance thresholds.
3. Analyze the datasets and download an editable PowerPoint report, printable HTML report, or CSV summary. Synthetic CSV data are provided through the demo button.

The toolkit computes delivered charge and energy with trapezoidal integration; reference-capacity percentage is not an inferred battery state of charge. Verify measurement units and engineering limit choices. The plotted data may be downsampled while numerical integration uses every analyzed point. Do not rely on this tool as a substitute for independent validation or safety qualification.

Third-party browser dependencies are bundled locally; their license notices are in `THIRD_PARTY_LICENSES.txt`. Feedback and reproducible issues: https://github.com/ExploreBivab/openbench-lab/issues (please use synthetic/nonconfidential measurement data).
