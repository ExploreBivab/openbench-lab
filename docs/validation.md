# Validation project guide

## Verification available in this repository
Run the automated suite with `python -m unittest discover -s tests -v`. It covers constant load, irregular samples, interpolated cutoff, competing time limits, invalid input, reference capacity, acceptance, HTML escaping, a real loopback HTTP request and a two-dataset command line run.

The bundled synthetic cells are fictional examples, not vendor measurements. At a 2.2 V cutoff:
- Cell A ends at 2550 s and delivers 7.083333 mAh.
- Cell B ends at 2200 s and delivers 6.111111 mAh.
- The illustrative acceptance limits of 6.5 mAh and 2300 s pass A and fail B.

## Independent lab validation (not performed by this release)
1. Obtain a calibrated instrument and a stable, safe test load within equipment and cell specifications.
2. Record instrument model, calibration status, configuration, sample interval, temperature and cutoff definition.
3. Compare exported data against an independent reference calculation using the documented formulas.
4. Repeat measurements under equivalent conditions; quantify error/variability.
5. Publish only synthetic or explicitly shareable data and report numerical differences without hiding outliers.

## Suggested acceptance of the software
For constant-current synthetic inputs, agree with the analytical result within stated floating-point tolerance. For real data, define an uncertainty budget and tolerances before testing. OpenBench does not include a certified hardware test procedure or instrument drivers.
