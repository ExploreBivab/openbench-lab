# Numerical benchmark — MATLAB-compatible coulomb counting

**Status (20 December 2026):** Independent exact rational-arithmetic reference vs OpenBench Lab browser and Python engines **PASS**. Actual MATLAB/Simscape execution **not performed** (MATLAB runtime unavailable). The supplied MATLAB script is ready to run and assert against the same reference traces; it is not a claimed MATLAB test result.

## Common inputs

Use the fictional measurements in [cell A](../web/sample_cell_a.csv) and [cell B](../web/sample_cell_b.csv). Time in seconds, current in mA, voltage in V; positive discharge current. Use 2.2 V cutoff, no time limit, 9 mAh reference capacity, 100% initial SOC, and linear interpolation at the first cutoff crossing. The reference capacity is illustrative, not a rating for any real product.

| Dataset | Analyzed points | Duration (s) | End V | Charge (mAh) | Energy (mWh) | Delivered % | Remaining SOC % |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 6 | 2550 | 2.200 | 7.083333333 | 19.954166667 | 78.703703704 | 21.296296296 |
| B | 5 | 2200 | 2.200 | 6.111111111 | 16.869444444 | 67.901234568 | 32.098765432 |

The independent reference uses Python Fraction (exact rational arithmetic until conversion for output). Each browser trace field is compared point by point against that reference; Python final metrics are checked separately. Maximum absolute error across all seven browser trace columns, and separately across six Python summary quantities, was 4.55e-13 for each dataset (tolerance 1e-9 in each column's own units). This tests implementation consistency on these datasets only, not actual cell SOC accuracy.

## Reproduce

From repository root:
- `python docs/benchmark.py` (Python 3.10+ and Node.js installed).
- In MATLAB, run `run('docs/benchmark.m')`. The script uses native `cumtrapz` for integration and asserts all trace values against [A](benchmark_expected_a.csv) and [B](benchmark_expected_b.csv). Record MATLAB version and actual output before claiming a MATLAB benchmark pass.

## Reference and scope

- [MathWorks Simscape Battery: SOC Estimator (Coulomb Counting, Variable Capacity)](https://www.mathworks.com/help/simscape-battery/ref/socestimatorcoulombcountingvariablecapacity.html) — shared underlying current-integration principle, with current sign and units matched.
- [MATLAB cumtrapz](https://www.mathworks.com/help/matlab/ref/cumtrapz.html) — numerical trapezoidal integration.
- [MathWorks: SOC Estimator (Kalman Filter, Variable Capacity)](https://www.mathworks.com/help/simscape-battery/ref/socestimatorkalmanfiltervariablecapacity.html) — an advanced model not implemented here.

OpenBench analyzes measured discharge logs, independent of cell form factor or chemistry, including primary and rechargeable cells or packs, provided measurements and reference capacity apply to that same tested device and conditions. The integration estimates delivered charge and energy; remaining SOC is conditional on a valid initial SOC and usable capacity. It does not model charge/reversal, aging, temperature, rate effects, cell imbalance or electrochemical dynamics, and is not a battery-safety qualification tool. No affiliation or compatibility certification is claimed.
