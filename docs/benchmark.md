# Numerical benchmark — MATLAB-compatible coulomb counting

**Status (20 December 2026): PASS — native MATLAB R2025b Update 7**, independent exact rational-arithmetic reference, browser and Python engines. [Verified CI execution log](https://github.com/ExploreBivab/openbench-lab/actions/runs/50654695335/job/156303841200#step:4:7). This is a native MATLAB numerical integration test, not a Simscape block or physical-cell validation.

## Common inputs

Use the fictional measurements in [cell A](../web/sample_cell_a.csv) and [cell B](../web/sample_cell_b.csv). Time in seconds, current in mA, voltage in V; positive discharge current. Use 2.2 V cutoff, no time limit, 9 mAh reference capacity, 100% initial SOC, and linear interpolation at the first cutoff crossing. The reference capacity is illustrative, not a rating for any real product.

| Dataset | Analyzed points | Duration (s) | End V | Charge (mAh) | Energy (mWh) | Delivered % | Remaining SOC % |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 6 | 2550 | 2.200 | 7.083333333 | 19.954166667 | 78.703703704 | 21.296296296 |
| B | 5 | 2200 | 2.200 | 6.111111111 | 16.869444444 | 67.901234568 | 32.098765432 |

The independent reference uses Python Fraction (exact rational arithmetic until conversion for output). Each browser trace field is compared point by point against that reference; Python final metrics are checked separately. Maximum absolute error across all seven browser trace columns, and separately across six Python summary quantities, was 4.55e-13 for each dataset (tolerance 1e-9 in each column's own units). This tests implementation consistency on these datasets only, not actual cell SOC accuracy.

## Native MATLAB execution evidence

GitHub Actions run [#1](https://github.com/ExploreBivab/openbench-lab/actions/runs/50654695335), commit `2b54ee329eb9df529740c79367ed708706dbddc0`, MATLAB version `25.2.0.3360999 (R2025b) Update 7`, completed successfully on 20 December 2026. The log reports:

```text
Cell a: 6 points; max absolute error 4.54747350886e-13; PASS
Cell b: 5 points; max absolute error 4.54747350886e-13; PASS
```

| Dataset | MATLAB vs exact reference max absolute error | Tolerance | Verdict |
|---|---:|---:|---|
| A | 4.54747350886e-13 | 1e-9 | PASS |
| B | 4.54747350886e-13 | 1e-9 | PASS |

The summary above shows reference values; the MATLAB workflow asserts all seven trace columns against these same reference values. The log reports maximum errors, not separately printed MATLAB endpoint values. The browser/Python comparisons are independent checks against the same reference.

## Reproduce

From repository root:
- `python docs/benchmark.py` (Python 3.10+ and Node.js installed).
- In MATLAB, run `run('docs/benchmark.m')`. The script uses native `cumtrapz` for integration and asserts all trace values against [A](benchmark_expected_a.csv) and [B](benchmark_expected_b.csv). The [official MathWorks GitHub Actions workflow](../.github/workflows/matlab-benchmark.yml) runs the same script on MATLAB R2025b. See the verified first run above.

## Reference and scope

- [MathWorks Simscape Battery: SOC Estimator (Coulomb Counting, Variable Capacity)](https://www.mathworks.com/help/simscape-battery/ref/socestimatorcoulombcountingvariablecapacity.html) — shared underlying current-integration principle, with current sign and units matched.
- [MATLAB cumtrapz](https://www.mathworks.com/help/matlab/ref/cumtrapz.html) — numerical trapezoidal integration.
- [MathWorks: SOC Estimator (Kalman Filter, Variable Capacity)](https://www.mathworks.com/help/simscape-battery/ref/socestimatorkalmanfiltervariablecapacity.html) — an advanced model not implemented here.

OpenBench analyzes measured discharge logs, independent of cell form factor or chemistry, including primary and rechargeable cells or packs, provided measurements and reference capacity apply to that same tested device and conditions. The integration estimates delivered charge and energy; remaining SOC is conditional on a valid initial SOC and usable capacity. It does not model charge/reversal, aging, temperature, rate effects, cell imbalance or electrochemical dynamics, and is not a battery-safety qualification tool. No affiliation or compatibility certification is claimed.
