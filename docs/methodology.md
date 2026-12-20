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
