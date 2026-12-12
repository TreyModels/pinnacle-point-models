# P21b tables (made by analyze_p21b.py)

Ratio = median relight(trace) / median relight(baseline), paired bootstrap 95% interval over 25 seeds; baseline from P21.


## q* by noise (rows) and pointer use (columns), M = 1024

| noise | pointer 0.25 | pointer 0.5 | pointer 0.75 | pointer 1 |
|---|---|---|---|---|
| 0 | 0.1 | 0.1 | 0.1 | 0.1 |
| 0.1 | 0.1 | 0.1 | 0.1 | 0.1 |
| 0.2 | 0.1 | 0.1 | 0.1 | 0.1 |
| 0.35 | 0.1 | 0.1 | 0.1 | 0.1 |
| 0.5 | 0.1 | 0.1 | 0.1 | 0.1 |

q = 0 (all marks say "ate here"): ratio 1.22 (0.75-2.60), median 11 vs baseline 9.

## q* by noise (rows) and pointer use (columns), M = 16384

| noise | pointer 0.25 | pointer 0.5 | pointer 0.75 | pointer 1 |
|---|---|---|---|---|
| 0 | 0.1 | none | none | none |
| 0.1 | 0.5 | 0.5 | 1 | none |
| 0.2 | 0.1 | 0.75 | none | none |
| 0.35 | 0.2 | 0.5 | none | none |
| 0.5 | 0.5 | 0.5 | none | none |

q = 0 (all marks say "ate here"): ratio 0.68 (0.27-1.13), median 126 vs baseline 185.

## q* by noise (rows) and pointer use (columns), M = 64

| noise | pointer 0.5 |
|---|---|
| 0 | none |
| 0.2 | none |

q = 0 (all marks say "ate here"): ratio 1.00 (0.50-1.00), median 1 vs baseline 1.

## Main cell dose curve (M = 1,024, pointer 0.5): ratio (95% interval), median relight years, share never relit

| q | noise 0 | noise 0.1 | noise 0.2 | noise 0.35 | noise 0.5 |
|---|---|---|---|---|---|
| 0 | 1.22 (0.75-2.60) med 11 never 0.00 | 1.22 (0.75-2.60) med 11 never 0.00 | 1.22 (0.75-2.60) med 11 never 0.00 | 1.22 (0.75-2.60) med 11 never 0.00 | 1.22 (0.75-2.60) med 11 never 0.00 |
| 0.1 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 |
| 0.2 | 0.11 (0.09-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 |
| 0.35 | 0.11 (0.09-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 |
| 0.5 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 |
| 0.75 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 |
| 1 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.09-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 | 0.11 (0.07-0.20) med 1 never 0.00 |

Baseline at M = 1,024: median relight 9, share never relit 0.00, share not lit before break 0.00.

## Verdict

q* at noise 0, 0.1, 0.2 (M = 1,024, pointer 0.5): 0.1, 0.1, 0.1. Headline q* = 0.1. **Verdict: robust.**

## Cells where marks are worse than baseline (lower 95%% limit of ratio above 1)

1 of 255 cells.

| M | q | noise | pointer | ratio (95%) | trace median | baseline median | trace never relit | baseline never relit |
|---|---|---|---|---|---|---|---|---|
| 16384 | 0.75 | 0.5 | 1 | 1.63 (1.02-2.01) | 301 | 185 | 0.84 | 0.32 |

Cells where the point ratio is above 1 (any interval): 29.

## Pointer use and false marks: ratio at q = 1 and q = 0.5, by noise and pointer (M = 1,024 and 16,384)


M = 1024, q = 0.5

| noise | pointer 0.25 | pointer 0.5 | pointer 0.75 | pointer 1 |
|---|---|---|---|---|
| 0 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 |
| 0.1 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 |
| 0.2 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 |
| 0.35 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 |
| 0.5 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.09-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.08 |

M = 1024, q = 1

| noise | pointer 0.25 | pointer 0.5 | pointer 0.75 | pointer 1 |
|---|---|---|---|---|
| 0 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 |
| 0.1 | 0.11 (0.09-0.20) never 0.00 | 0.11 (0.09-0.20) never 0.00 | 0.11 (0.09-0.20) never 0.00 | 0.11 (0.09-0.20) never 0.00 |
| 0.2 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.09-0.20) never 0.00 |
| 0.35 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 |
| 0.5 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 | 0.11 (0.07-0.20) never 0.00 |

M = 16384, q = 0.5

| noise | pointer 0.25 | pointer 0.5 | pointer 0.75 | pointer 1 |
|---|---|---|---|---|
| 0 | 0.01 (0.00-0.01) never 0.12 | 0.01 (0.00-0.04) never 0.08 | 0.02 (0.00-1.38) never 0.32 | 1.63 (0.10-1.91) never 0.52 |
| 0.1 | 0.01 (0.00-0.02) never 0.04 | 0.01 (0.00-0.40) never 0.12 | 1.63 (0.02-1.91) never 0.52 | 0.11 (0.00-1.74) never 0.36 |
| 0.2 | 0.01 (0.00-0.01) never 0.08 | 0.01 (0.00-1.00) never 0.20 | 0.01 (0.00-0.63) never 0.24 | 1.63 (1.00-2.01) never 0.80 |
| 0.35 | 0.01 (0.00-0.01) never 0.00 | 0.01 (0.00-0.15) never 0.16 | 0.01 (0.00-1.75) never 0.28 | 1.63 (1.00-2.01) never 0.68 |
| 0.5 | 0.01 (0.00-0.01) never 0.08 | 0.01 (0.00-0.03) never 0.04 | 0.43 (0.01-1.91) never 0.40 | 1.63 (1.00-2.01) never 0.72 |

M = 16384, q = 1

| noise | pointer 0.25 | pointer 0.5 | pointer 0.75 | pointer 1 |
|---|---|---|---|---|
| 0 | 0.01 (0.00-0.01) never 0.04 | 0.01 (0.00-0.82) never 0.28 | 1.34 (0.01-1.91) never 0.48 | 1.25 (0.40-1.95) never 0.48 |
| 0.1 | 0.01 (0.00-0.29) never 0.12 | 0.01 (0.00-0.14) never 0.16 | 0.01 (0.00-0.28) never 0.16 | 1.63 (0.01-1.95) never 0.64 |
| 0.2 | 0.01 (0.00-0.10) never 0.00 | 0.01 (0.00-0.02) never 0.16 | 0.01 (0.00-0.74) never 0.20 | 1.63 (0.97-2.01) never 0.68 |
| 0.35 | 0.01 (0.00-0.01) never 0.00 | 0.01 (0.00-0.01) never 0.08 | 0.14 (0.00-1.04) never 0.28 | 0.93 (0.00-1.91) never 0.44 |
| 0.5 | 0.01 (0.00-0.01) never 0.04 | 0.01 (0.00-0.03) never 0.08 | 1.18 (0.00-1.95) never 0.48 | 1.63 (0.02-1.95) never 0.60 |
