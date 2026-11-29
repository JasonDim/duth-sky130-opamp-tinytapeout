# dcpoint: rev3 vs rev4C (full-wrapper R+C)

| section | entries rev3/C | entries with errors rev3/C | null values rev3/C | metric | max abs Δ | max rel Δ | where |
|---|---|---|---|---|---|---|---|
| normal | 11/11 | 0/0 | 0/0 | idd | 1.000e-10 | 3.75e-07 | `('wrap_rc', 'fs', 125, 1.98)` |
| dcsol | 22/22 | 0/0 | 22/22 | idd | 9.000e-10 | 2.20e-06 | `('wrap_rc', 'ff_r9x70_r5x70', 125, 1.98, 'follower')` |
| ic | 616/616 | 0/0 | 0/0 | i_end | 1.000e-10 | 3.75e-07 | `('wrap_rc', 'fs', 125, 1.98, 0, 0, 1.98, 0)` |
| | | | | imax | 1.000e-09 | 4.55e-07 | `('wrap_rc', 'ss', 125, 1.62, 0.9, 0, 0, 1.62)` |
| | | | | n4_end | 1.000e-07 | 1.47e-07 | `('wrap_rc', 'ff', -40, 1.98, 1.14, 1.98, 0, 1.98)` |
| supply | 121/121 | 0/0 | 0/0 | i_end | 1.000e-10 | 6.60e-07 | `('wrap_rc', 'ss', -40, 1.62, 'ramp_100n')` |
| | | | | n4_end | 0.000e+00 | 0.00e+00 | `('wrap_rc', 'tt', 27, 1.8, 'ramp_1n')` |
| | | | | vo_end | 0.000e+00 | 0.00e+00 | `('wrap_rc', 'tt', 27, 1.8, 'ramp_1n')` |

ic: IDD at the end of every forced-state transient, rev4C: 112.15 … 409.88 µA; normal operating IDD over the 11 conditions: 112.65 … 409.50 µA.
dcsol: DC solutions with IDD > 1 mA (rev4C): 0; null net4 values are expected (net4 not saved in that test).
