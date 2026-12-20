# Numerical method

For adjacent samples indexed i and i+1, let t be seconds, V volts and I milliamps.

Delivered capacity:
```
Q_mAh = sum((t[i+1] - t[i]) * (I[i] + I[i+1]) / 7200)
```

Delivered energy (sampled power trapezoid):
```
E_mWh = sum((t[i+1] - t[i]) * (V[i]*I[i] + V[i+1]*I[i+1]) / 7200)
```

Example: constant 3 V and 10 mA for 1 hour delivers 10 mAh and 30 mWh.

For a descending voltage threshold bracket, use fraction
```
f = (V[i] - cutoff) / (V[i] - V[i+1])
```
to interpolate time, voltage and current and terminate integration at that point. A duration limit may also clip an interval. The earlier event wins; a tie is classified as a voltage cutoff. If the first point is at/below cutoff, the interval is zero. If no event occurs, report end_of_data without claiming complete discharge.

Average current = delivered mAh * 3600 / duration_s. A zero-duration run reports 0 for mean current by convention.

If a reference capacity C is provided, delivered percentage = 100 Q/C, which may exceed 100 for a measurement that exceeds the provided reference. It is not clamped and is not claimed as remaining SOC. Absolute SOC requires a suitable validated capacity model, initial conditions and potentially temperature, chemistry, aging and load compensation.

## Limits of interpretation
- Integration approximates the continuous signal between measurements; sparse or noisy samples and missed short transients create uncertainty.
- Sampled-power trapezoid is not exact integration of a product of two linearly varying signals. This convention is deterministic and tested.
- Cutoff is first crossing, not debounced or sustained undervoltage. Filter upstream only with a documented method.
- No correction for instrument uncertainty, self-discharge, temperature or fixture resistance.
- Data beyond the analysis endpoint is not included; endpoints prior to recording are not inferred.
- Compare only matched load, cutoff, temperature, sampling and cell conditions. An early end-of-data is not equivalent to surviving a specified test.
- Results do not substitute for electrical or battery safety qualification.

### Estimated remaining SOC
With both known initial SOC (%) and a supplied reference capacity (mAh), estimated final SOC = initial SOC − 100 Q/C. No estimate is shown if either input is missing or measured charge exceeds the available initial capacity. The model assumes capacity is valid under the test conditions; it is not a validated absolute SOC estimate. Voltage labels use three decimal places without rounding input measurements.

## Capacity-based screening and SOC interpretation

**Delivered capacity (%) = 100 × integrated discharge (mAh) / comparable reference capacity (mAh).** Higher means more charge delivered during the observed test, not more remaining. The default illustrative screening bands are PASS ≥75%, PARTIALLY ACCEPTABLE ≥50% and <75%, NOT ACCEPTABLE <50%. Select a stricter 80% pass threshold if required by your approved test procedure. Grade is N/A without reference capacity. These are configurable screening bands, not universal battery standards or safety qualification. Always match load, cutoff, temperature and test duration; an incomplete log gives only observed delivery.

**Estimated final SOC (%) = known initial SOC − delivered capacity (%).** SOC describes remaining charge, not delivered capacity or health. Example: with 10 mAh reference, 100% initial SOC and 8 mAh delivered, delivery is 80% (PASS at 75% or 80%) and estimated remaining SOC is 20%. A fully discharged battery at the specified endpoint can perform well despite low final SOC. A higher final SOC is preferable only when a specified reserve is the objective. Without known initial SOC or with inconsistent inputs, SOC is N/A. Reference capacity should reflect usable capacity under matching conditions; a datasheet rating alone does not validate SOC. SOH is present full-charge capacity divided by rated capacity, not estimated here.

Additional capacity/time acceptance checks remain separate; a capacity grade does not override failed checks. Use unrounded values for grading and 3 decimal places for displayed voltage.
