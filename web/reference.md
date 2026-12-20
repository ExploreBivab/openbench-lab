# OpenBench Lab | Measurement reference

## Start here
1. Open measurement_template.csv in Excel or a spreadsheet editor. Keep the three column names unchanged. Enter your own measured values and save as CSV (UTF-8) or .xlsx.
2. Use one file or one worksheet per test/cell. Do not combine unrelated tests in one column. At least two complete measurement rows are required. Time must strictly increase. Voltage and current must be finite and nonnegative; current means discharge magnitude, not signed charging current.
3. Open https://explorebivab.github.io/openbench-lab/ and select your file. Confirm the worksheet, columns and units, then click Add dataset. Repeat for additional tests (maximum six). For the provided template use seconds, V and mA. If using text timestamps, use MM:SS or HH:MM:SS; for Excel fractional days choose Excel day fraction.
4. Enter optional analysis settings, click Analyze measurements, then Download PowerPoint. Sample files are synthetic, not battery specifications.

## Columns
| Column | Meaning | Example |
|---|---|---|
| time_s | Measurement timestamp in seconds; elapsed time is measured from the first sample | 60 |
| voltage_v | Measured terminal voltage under the applied load, in volts | 3.0 |
| current_ma | Measured discharge current, milliamps, positive | 10 |

Do not use rated voltage in place of a measurement, combine mA and A, or enter units inside numeric cells. For a test log with different units, select the actual units during import.

## Settings
| Field | Meaning / where to get it |
|---|---|
| Report label | Optional test identifier, e.g. Cell A vs Cell B |
| Cutoff (V) | Lowest allowed loaded voltage, taken from the battery/device specification or approved validation procedure; analysis ends at its first crossing |
| Time limit (min) | Maximum elapsed test time from your test protocol; leave blank to use the recorded duration or cutoff |
| Reference capacity (mAh) | Nominal/rated capacity from the cell manufacturer's datasheet, for matching load, temperature and cutoff where possible. Alternatively use an independently measured reference under the same conditions. Leave blank if unknown |
| Initial SOC (%) | Known starting state of charge (0–100%). Enter 100 only if the battery is known to be full. Requires reference capacity. Shared by all runs. |
| Min. delivered (mAh) | Required delivered charge from the approved acceptance specification, not necessarily the rated capacity |
| Min. duration (min) | Required operating time under the specified test conditions; leave blank if not defined |

All numerical settings are optional. No reference = no capacity grade; no additional minimum limits = no additional PASS/FAIL. If both cutoff and time limit are set, the first reached is used. Cutoff crossing is interpolated between samples; a test beginning below cutoff has zero analyzed duration.

## Formula reference
Let t be elapsed time in seconds, I be measured current in mA and V be loaded voltage in V. For consecutive samples A and B, Δt = t_B − t_A.

- Delivered charge Q (mAh) = Σ [(I_A + I_B)/2 × Δt/3600].
- Instantaneous power P (mW) = V × I.
- Delivered energy E (mWh) = Σ [(V_A I_A + V_B I_B)/2 × Δt/3600].
- Duration (min) = (last analyzed time − first time)/60.
- Average current (mA) = Q × 3600 / duration in seconds, when duration is positive.
- Reference capacity delivered (%) = 100 × Q / reference capacity. This is a utilization ratio, NOT remaining SOC, state of health, or efficiency. A value above 100% is possible; do not clamp it.
- Estimated final SOC (%) = initial SOC (%) − 100 × Q / reference capacity. Requires both known initial SOC and a comparable capacity. N/A if unknown or if delivered charge exceeds available charge. Not a validated SOC model.
- Voltage values display three decimal places (0.001 V); integration retains original measurement precision.
- Cutoff interpolation: f = (V_A − V_cutoff)/(V_A − V_B); t_cutoff = t_A + f × (t_B − t_A). Current and voltage at cutoff are linearly interpolated.
- Acceptance: each configured minimum is compared inclusively with the measured result; all configured criteria must pass.

Example: 10 mA constant for 30 min with voltage decreasing linearly from 3.0 V to 2.5 V gives Q = 5 mAh and E = 13.75 mWh. With a supplied 10 mAh reference, delivered reference capacity is 50%; with known initial SOC of 100%, the estimated final SOC is 50%. Without initial SOC it is unavailable.

## Interpretation and limitations
Compare batteries under matched loads, temperature, sample interval, cutoff and protocol. Higher delivered charge alone does not prove a universally better battery. Graphs show sampled terminal voltage/current, not open-circuit voltage. The integration assumes trapezoidal segments and cannot recover missing measurements or sudden changes between samples. For large datasets charts are downsampled, but all analyzed measurements are integrated. The app supports .csv/.xlsx; not legacy .xls. Workbooks use cached numeric formula results only. Use nonconfidential data when submitting feedback. Validate against your own test procedure before relying on a result.

### Audit trace
The analyzed trace CSV includes each accepted sample and any interpolated endpoint, elapsed seconds, full-precision voltage/current, cumulative charge and energy, delivered reference percentage, and estimated remaining SOC (blank when assumptions are invalid). Review automatically suggested units before analysis. The browser plots cumulative delivered capacity and estimated SOC when available.

License: MIT | https://github.com/ExploreBivab/openbench-lab

## Capacity-based screening and SOC interpretation

**Delivered capacity (%) = 100 × integrated discharge (mAh) / comparable reference capacity (mAh).** Higher means more charge delivered during the observed test, not more remaining. The default illustrative screening bands are PASS ≥75%, PARTIALLY ACCEPTABLE ≥50% and <75%, NOT ACCEPTABLE <50%. Select a stricter 80% pass threshold if required by your approved test procedure. Grade is N/A without reference capacity. These are configurable screening bands, not universal battery standards or safety qualification. Always match load, cutoff, temperature and test duration; an incomplete log gives only observed delivery.

**Estimated final SOC (%) = known initial SOC − delivered capacity (%).** SOC describes remaining charge, not delivered capacity or health. Example: with 10 mAh reference, 100% initial SOC and 8 mAh delivered, delivery is 80% (PASS at 75% or 80%) and estimated remaining SOC is 20%. A fully discharged battery at the specified endpoint can perform well despite low final SOC. A higher final SOC is preferable only when a specified reserve is the objective. Without known initial SOC or with inconsistent inputs, SOC is N/A. Reference capacity should reflect usable capacity under matching conditions; a datasheet rating alone does not validate SOC. SOH is present full-charge capacity divided by rated capacity, not estimated here.

Additional capacity/time acceptance checks remain separate; a capacity grade does not override failed checks. Use unrounded values for grading and 3 decimal places for displayed voltage.

## MathWorks reference and battery scope

See [benchmark and MATLAB reproduction script](https://github.com/ExploreBivab/openbench-lab/blob/main/docs/benchmark.md) and [MathWorks Coulomb Counting](https://www.mathworks.com/help/simscape-battery/ref/socestimatorcoulombcountingvariablecapacity.html). Independent numerical parity and native MATLAB R2025b Update 7 passed; [verified execution log](https://github.com/ExploreBivab/openbench-lab/actions/runs/50654695335/job/156303841200#step:4:7). Applicable to discharge measurements across chemistries and cell/pack form factors; SOC requires a known starting SOC and comparable usable capacity. Not a charge, thermal, aging or safety model.
