# Three economies (rev T3): Monte Carlo
40 paired draws (game at dawn/dusk vs any hour, same seed), 3000 years each

| outcome (game at any hour) | p10 | median | p90 |
|---|---|---|---|
| tide_coast | 0 | 0.00326 | 0.0494 |
| sched_inland | 9.55e-05 | 0.00284 | 0.0226 |
| sched_coast | 0 | 0.00385 | 0.0358 |
| pay_coast | 0.142 | 0.187 | 0.265 |
| pay_inland | 0.154 | 0.199 | 0.282 |
| gini_coast | 0.118 | 0.199 | 0.257 |
| gini_inland | 0.0873 | 0.137 | 0.183 |
| shellshare_coast | 0.432 | 0.578 | 0.762 |
| held_tide | 0 | 0 | 0 |
| tide_origins | 1 | 3.5 | 16.1 |
| tide_losses | 1 | 7.5 | 31.2 |
| ritual | 0.00034 | 0.0117 | 0.123 |

| outcome (game at dawn/dusk) | p10 | median | p90 |
|---|---|---|---|
| tide_coast | 0 | 0.0042 | 0.0462 |
| sched_inland | 0 | 0.00414 | 0.0258 |
| sched_coast | 7.28e-05 | 0.00606 | 0.0481 |
| pay_coast | 0.141 | 0.187 | 0.264 |
| pay_inland | 0.153 | 0.198 | 0.282 |
| gini_coast | 0.127 | 0.199 | 0.252 |
| gini_inland | 0.0878 | 0.133 | 0.176 |
| shellshare_coast | 0.422 | 0.559 | 0.763 |
| held_tide | 0 | 0 | 0 |
| tide_origins | 1 | 6 | 16.1 |
| tide_losses | 0.9 | 8.5 | 26.3 |
| ritual | 0.000551 | 0.0122 | 0.151 |

## Paired effect of dawn/dusk game (dawn/dusk minus any hour)
- sched_inland: mean +0.0008 [-0.0006, +0.0023]; higher in 25/40, lower in 13
- tide_coast: mean -0.0189 [-0.0594, +0.0217]; higher in 13/40, lower in 24
- held_tide: mean -0.0179 [-0.0610, +0.0251]; higher in 2/40, lower in 2
- tide_origins: mean +0.4750 [-0.8473, +1.7973]; higher in 20/40, lower in 15
- pay_coast: mean -0.0025 [-0.0084, +0.0035]; higher in 27/40, lower in 13
- gini_coast: mean -0.0013 [-0.0044, +0.0019]; higher in 11/40, lower in 29
- tide map reached 10% of coastal adults: dawn/dusk 7/40 worlds (median year 1325.0), any hour 7/40 (median year 450.0)


## Sensitivity (dawn/dusk worlds): Spearman rho
| param | tide_coast | sched_inland | held_tide | pay_coast | gini_coast |
|---|---|---|---|---|---|
| mu | 0.61 | 0.72 | -0.12 | -0.29 | 0.41 |
| Ttrial | 0.25 | 0.28 | 0.03 | 0.16 | 0.04 |
| lam | -0.22 | -0.29 | 0.28 | 0.50 | -0.59 |
| phi | 0.06 | 0.38 | 0.02 | -0.04 | 0.17 |
| w | -0.06 | 0.17 | -0.06 | -0.06 | 0.03 |
| beta | -0.09 | -0.07 | 0.07 | 0.08 | -0.10 |
| v | 0.20 | 0.20 | 0.18 | -0.16 | 0.30 |
| mig | -0.25 | -0.28 | 0.22 | 0.05 | -0.29 |
| N | -0.09 | -0.18 | -0.01 | 0.15 | -0.13 |
| coast | -0.26 | -0.35 | -0.00 | 0.03 | -0.18 |
| r_in | -0.45 | -0.37 | -0.20 | 0.86 | -0.78 |
| thr | 0.18 | -0.09 | 0.39 | 0.32 | -0.13 |
| slh | -0.12 | -0.14 | -0.15 | 0.09 | -0.14 |
| rho | 0.11 | 0.04 | -0.05 | -0.15 | 0.12 |
| c | 0.02 | 0.08 | 0.09 | -0.20 | 0.15 |
| mur | -0.21 | -0.37 | 0.15 | -0.04 | -0.18 |
| p_hunt | -0.06 | 0.06 | 0.05 | 0.22 | -0.06 |

|rho| above ~0.32 is beyond noise for n=40.
