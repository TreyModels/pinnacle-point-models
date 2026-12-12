# P21 tables (made by models/niche/analyze_p21.py)

Worlds: 12600 main, 300 sensitivity, 140 dig runs. Seeds per cell: [25]. Relighting censored at 300 years (counted as 301).

## Main cell (priced slots, L = 3, M = 1,024, G_meet = 1), n = 25

| arm | median relight (years) | censored | median first discovery | shared days/yr | food/person/yr | free slots after return | free slots in break |
|---|---|---|---|---|---|---|---|
| baseline | 9.0 | 0 | 11.0 | 52.4 | 59.5 | 3.08 | 3.05 |
| lore | 9.0 | 0 | 7.0 | 45.9 | 58.2 | 1.96 | 2.18 |
| trace | 1.0 | 0 | 15.0 | 53.6 | 70.7 | 2.39 | 3.03 |
| decoy | 9.0 | 0 | 10.0 | 56.9 | 63.4 | 2.98 | 2.99 |
| place | 8.0 | 0 | 10.0 | 55.6 | 61.5 | 2.78 | 2.98 |
| moon | 1.0 | 0 | 4.0 | 65.0 | 74.5 | 3.00 | 3.03 |
| scrambled | 7.0 | 0 | 10.0 | 90.0 | 89.6 | 2.92 | 3.02 |

Ratios (95% paired bootstrap): trace/baseline relight 0.11 (0.07-0.20); decoy/baseline 1.00 (0.71-2.40); place/baseline 0.89 (0.50-2.60); lore/baseline 1.00 (0.52-2.20); trace/decoy 0.11 (0.07-0.12); moon/baseline shared days 1.24 (1.07-1.43); scrambled/baseline 1.72 (1.56-1.92).

## Rules: cells where each holds

| rule | realistic cells | high cells | main cell |
|---|---|---|---|
| 1. trace <= half baseline and decoy not | 18 of 32 | 27 of 40 | True |
| 2. trace no faster than decoy (CI of ratio reaches 1) | 16 of 32 | 20 of 40 | False |
| 3. moon >= 2x shared days and scrambled not | 0 of 32 | 0 of 40 | False |
| 4. baseline within 25% of best arm on all three outcomes | 6 of 32 | 0 of 40 | False |
| reverse: lore faster than trace (CI below 1) | 0 of 32 | 0 of 40 | False |

Reverse check as pre-registered (priced slots, M = 16,384): lore faster than trace in 0 of 12 cells; lore faster than place marks in 0 of 12.

Post hoc (not pre-registered): the same check with fixed slots: lore faster than trace in 0 of 12 cells.

Best arm on relight across the 32 realistic cells (ties go to the first arm listed): baseline 12, trace 10, lore 10.
Best arm on shared days across the 32 realistic cells (ties go to the first arm listed): scrambled 26, moon 6.
Best arm on food across the 32 realistic cells (ties go to the first arm listed): scrambled 16, lore 6, trace 6, moon 4.

Rule 4 fails in 26 realistic cells. Which outcome breaks it (count of realistic cells where baseline is NOT within 25%): relight 20, shared days 17, food 17.

## Median relighting time after a 100-year break, priced slots (years; G_meet = 1)

| L | M | baseline | lore | trace | decoy | place | moon | scrambled | trace/base | decoy/base | lore/base |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 64 | 2 | 2 | 1 | 2 | 1 | 2 | 2 | 0.50 (0.25-0.50) | 1.00 (0.33-1.50) | 1.00 (0.50-2.00) |
| 1 | 1024 | 30 | 16 | 1 | 20 | 25 | 17 | 27 | 0.03 (0.02-0.07) | 0.67 (0.30-2.21) | 0.53 (0.19-2.18) |
| 1 | 16384 | 210 | 301* | 120 | 301* | 301* | 153 | 301* | 0.57 (0.00-2.79) | 1.43 (1.00-3.10) | 1.43 (0.78-2.79) |
| 3 | 64 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1.00 (0.50-1.00) | 1.00 (0.50-2.00) | 1.00 (0.50-2.00) |
| 3 | 1024 | 9 | 9 | 1 | 9 | 8 | 1 | 7 | 0.11 (0.07-0.20) | 1.00 (0.71-2.40) | 1.00 (0.52-2.20) |
| 3 | 16384 | 185 | 154 | 2 | 277 | 207 | 2 | 235 | 0.01 (0.00-1.01) | 1.50 (0.55-1.95) | 0.83 (0.38-1.41) |
| 7 | 64 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1.00 (1.00-1.00) | 1.00 (1.00-1.00) | 1.00 (1.00-1.00) |
| 7 | 1024 | 7 | 7 | 1 | 8 | 8 | 2 | 6 | 0.14 (0.10-0.25) | 1.14 (0.57-2.80) | 1.00 (0.50-2.14) |
| 7 | 16384 | 86 | 109 | 1 | 225 | 97 | 1 | 129 | 0.01 (0.01-0.51) | 2.62 (1.08-3.84) | 1.27 (0.58-1.97) |
| 14 | 64 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1.00 (0.50-1.00) | 1.00 (0.50-1.00) | 1.00 (0.50-2.00) |
| 14 | 1024 | 13 | 7 | 1 | 8 | 4 | 2 | 5 | 0.08 (0.06-0.10) | 0.62 (0.36-0.92) | 0.54 (0.27-0.80) |
| 14 | 16384 | 206 | 98 | 1 | 185 | 167 | 1 | 192 | 0.00 (0.00-0.01) | 0.90 (0.45-1.46) | 0.48 (0.27-1.65) |

## Median relighting time after a 100-year break, fixed slots (years; G_meet = 1)

| L | M | baseline | lore | trace | decoy | place | moon | scrambled | trace/base | decoy/base | lore/base |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 64 | 2 | 1 | 1 | 1 | 1 | 1 | 1 | 0.50 (0.33-1.00) | 0.50 (0.33-2.00) | 0.50 (0.33-1.00) |
| 1 | 1024 | 26 | 1 | 1 | 28 | 17 | 11 | 28 | 0.04 (0.03-0.10) | 1.08 (0.62-3.00) | 0.04 (0.03-0.10) |
| 1 | 16384 | 274 | 37 | 182 | 301* | 301* | 46 | 203 | 0.66 (0.00-1.20) | 1.10 (1.00-1.59) | 0.14 (0.00-1.11) |
| 3 | 64 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1.00 (0.50-1.00) | 1.00 (1.00-2.00) | 1.00 (0.50-1.00) |
| 3 | 1024 | 7 | 1 | 1 | 11 | 14 | 1 | 7 | 0.14 (0.11-0.25) | 1.57 (0.90-4.00) | 0.14 (0.11-0.25) |
| 3 | 16384 | 123 | 1 | 1 | 196 | 144 | 2 | 181 | 0.01 (0.00-0.29) | 1.59 (0.52-3.61) | 0.01 (0.00-0.11) |
| 7 | 64 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1.00 (1.00-1.00) | 1.00 (1.00-1.00) | 1.00 (1.00-1.00) |
| 7 | 1024 | 6 | 1 | 1 | 7 | 11 | 1 | 8 | 0.17 (0.11-0.33) | 1.17 (0.78-2.67) | 0.17 (0.11-0.33) |
| 7 | 16384 | 175 | 1 | 1 | 109 | 100 | 1 | 77 | 0.01 (0.00-0.54) | 0.62 (0.27-1.72) | 0.01 (0.00-0.01) |
| 14 | 64 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1.00 (0.50-1.00) | 1.00 (0.50-1.00) | 1.00 (0.50-1.00) |
| 14 | 1024 | 7 | 1 | 1 | 9 | 7 | 2 | 13 | 0.14 (0.09-0.20) | 1.29 (0.75-2.17) | 0.14 (0.09-0.20) |
| 14 | 16384 | 191 | 1 | 85 | 179 | 107 | 2 | 145 | 0.45 (0.00-3.32) | 0.94 (0.47-3.65) | 0.01 (0.00-0.37) |

`*`: more than half the worlds censored at 300 years.

## Rule 1 by meeting gain and search difficulty (cells passing, out of 8 = 4 lead times x 2 slot modes)

| M | G 0 | G 1 | G 3 |
|---|---|---|---|
| 64 | 1 | 1 | 1 |
| 1024 | 8 | 8 | 8 |
| 16384 | 6 | 6 | 6 |

## Shared-presence days a year (years 200-399), priced slots

| L | G | M | baseline | moon | scrambled | trace | moon/base | scrambled/base |
|---|---|---|---|---|---|---|---|---|
| 1 | 0 | 1024 | 59.8 | 60.0 | 66.9 | 50.7 | 1.00 (0.97-1.05) | 1.12 (1.09-1.15) |
| 1 | 1 | 1024 | 59.8 | 79.0 | 97.5 | 50.7 | 1.32 (1.25-1.40) | 1.63 (1.58-1.68) |
| 1 | 3 | 1024 | 59.8 | 82.8 | 98.1 | 50.7 | 1.38 (1.32-1.44) | 1.64 (1.59-1.69) |
| 3 | 0 | 1024 | 52.4 | 63.1 | 58.8 | 53.6 | 1.20 (1.04-1.38) | 1.12 (1.01-1.24) |
| 3 | 1 | 1024 | 52.4 | 65.0 | 90.0 | 53.6 | 1.24 (1.07-1.43) | 1.72 (1.56-1.92) |
| 3 | 3 | 1024 | 52.4 | 73.9 | 89.9 | 53.6 | 1.41 (1.23-1.59) | 1.71 (1.56-1.89) |
| 7 | 0 | 1024 | 67.2 | 86.5 | 70.3 | 59.3 | 1.29 (1.15-1.45) | 1.04 (0.91-1.22) |
| 7 | 1 | 1024 | 67.2 | 83.4 | 105.7 | 59.3 | 1.24 (1.08-1.43) | 1.57 (1.41-1.78) |
| 7 | 3 | 1024 | 67.2 | 84.6 | 100.8 | 59.3 | 1.26 (1.12-1.43) | 1.50 (1.36-1.70) |
| 14 | 0 | 1024 | 87.0 | 104.3 | 93.6 | 80.2 | 1.20 (1.11-1.30) | 1.08 (0.97-1.19) |
| 14 | 1 | 1024 | 87.0 | 103.0 | 127.5 | 80.2 | 1.18 (1.09-1.28) | 1.47 (1.35-1.58) |
| 14 | 3 | 1024 | 87.0 | 106.4 | 130.4 | 80.2 | 1.22 (1.14-1.32) | 1.50 (1.41-1.60) |

Largest moon/baseline shared-days ratio in any cell: 1.65 (1.50-1.82).

## Food per person per year (inland days, years 200-399), priced slots, M = 1,024

| L | G | baseline | lore | trace | decoy | place | moon | scrambled | best arm |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0 | 22.1 | 22.9 | 22.6 | 22.0 | 21.8 | 21.4 | 20.8 | lore |
| 1 | 1 | 67.5 | 64.9 | 64.0 | 67.0 | 67.0 | 83.7 | 97.3 | scrambled |
| 1 | 3 | 158.4 | 148.9 | 146.9 | 157.0 | 157.3 | 216.0 | 264.6 | scrambled |
| 3 | 0 | 16.8 | 17.6 | 21.8 | 18.0 | 17.3 | 21.7 | 14.9 | trace |
| 3 | 1 | 59.5 | 58.2 | 70.7 | 63.4 | 61.5 | 74.5 | 89.6 | scrambled |
| 3 | 3 | 144.9 | 139.2 | 168.5 | 154.2 | 149.9 | 202.2 | 250.5 | scrambled |
| 7 | 0 | 23.2 | 21.1 | 24.3 | 19.8 | 20.0 | 31.7 | 19.7 | moon |
| 7 | 1 | 76.4 | 66.7 | 76.5 | 67.2 | 67.3 | 95.5 | 107.0 | scrambled |
| 7 | 3 | 182.8 | 158.0 | 181.0 | 162.2 | 161.8 | 236.6 | 276.4 | scrambled |
| 14 | 0 | 26.3 | 27.9 | 29.2 | 26.3 | 25.3 | 34.6 | 25.2 | moon |
| 14 | 1 | 88.2 | 86.9 | 92.0 | 88.3 | 85.8 | 109.3 | 124.3 | scrambled |
| 14 | 3 | 211.9 | 205.0 | 217.5 | 212.3 | 206.8 | 269.1 | 341.8 | scrambled |

## Attention and lore survival (L = 3, G_meet = 1)

| slots | M | lore free slots before break | lore free slots in break | baseline free in break | lore tide stories alive at return (mean) | lore median relight | baseline median relight |
|---|---|---|---|---|---|---|---|
| priced | 64 | 1.46 | 1.99 | 3.00 | 0 | 1 | 1 |
| priced | 1024 | 1.49 | 2.18 | 3.05 | 0 | 9 | 9 |
| priced | 16384 | 1.67 | 2.13 | 3.00 | 0 | 154 | 185 |
| fixed | 64 | 0.21 | 0.19 | 3.04 | 284 | 1 | 1 |
| fixed | 1024 | 0.24 | 0.18 | 3.04 | 284 | 1 | 7 |
| fixed | 16384 | 0.90 | 0.32 | 3.05 | 258 | 1 | 123 |

## Sensitivity: q_point = 1 (every search follows a story or mark if one exists), L = 3, G_meet = 1

| slots | M | n | baseline | lore | trace | decoy | place | worlds lit before break (trace, decoy) |
|---|---|---|---|---|---|---|---|---|
| priced | 64 | 10 | 1 | 1 | 1 | 1 | 1 | 10, 10 |
| priced | 1024 | 10 | 8 | 7 | 1 | 8 | 10 | 10, 10 |
| priced | 16384 | 10 | 160 | 76 | 226 | 301 | 162 | 3, 2 |
| fixed | 64 | 10 | 1 | 1 | 1 | 1 | 1 | 10, 10 |
| fixed | 1024 | 10 | 7 | 1 | 1 | 8 | 13 | 10, 10 |
| fixed | 16384 | 10 | 144 | 1 | 301 | 301 | 146 | 1, 1 |

## Dig filter (20,000-year histories, L = 3, M = 1,024, G_meet = 1)

| slots | layers | arm | n | share of shore years with the practice | P(at least one 5,000+ yr gap) | mean share of layers holding it | power to tell from baseline (10 sites, share) | power (gap count) |
|---|---|---|---|---|---|---|---|---|
| priced | 10 | baseline | 10 | 0.984 | 0.63 | 1.000 | nan | nan |
| priced | 10 | lore | 10 | 0.984 | 0.62 | 1.000 | 0.00 | 0.04 |
| priced | 10 | trace | 10 | 0.997 | 0.63 | 1.000 | 0.00 | 0.05 |
| priced | 10 | decoy | 10 | 0.980 | 0.63 | 0.999 | 0.00 | 0.03 |
| priced | 10 | place | 10 | 0.987 | 0.62 | 1.000 | 0.00 | 0.04 |
| priced | 10 | moon | 10 | 0.994 | 0.62 | 1.000 | 0.00 | 0.04 |
| priced | 10 | scrambled | 10 | 0.982 | 0.63 | 1.000 | 0.00 | 0.03 |
| priced | 30 | baseline | 10 | 0.984 | 0.11 | 1.000 | nan | nan |
| priced | 30 | lore | 10 | 0.984 | 0.12 | 1.000 | 0.00 | 0.01 |
| priced | 30 | trace | 10 | 0.997 | 0.11 | 1.000 | 0.00 | 0.01 |
| priced | 30 | decoy | 10 | 0.980 | 0.11 | 0.999 | 0.00 | 0.01 |
| priced | 30 | place | 10 | 0.987 | 0.11 | 1.000 | 0.00 | 0.00 |
| priced | 30 | moon | 10 | 0.994 | 0.11 | 1.000 | 0.00 | 0.01 |
| priced | 30 | scrambled | 10 | 0.982 | 0.11 | 1.000 | 0.00 | 0.01 |
| priced | 100 | baseline | 10 | 0.984 | 0.00 | 1.000 | nan | nan |
| priced | 100 | lore | 10 | 0.984 | 0.00 | 1.000 | 0.00 | 0.00 |
| priced | 100 | trace | 10 | 0.997 | 0.00 | 1.000 | 0.00 | 0.00 |
| priced | 100 | decoy | 10 | 0.980 | 0.00 | 0.999 | 0.01 | 0.00 |
| priced | 100 | place | 10 | 0.987 | 0.00 | 1.000 | 0.00 | 0.00 |
| priced | 100 | moon | 10 | 0.994 | 0.00 | 1.000 | 0.00 | 0.00 |
| priced | 100 | scrambled | 10 | 0.982 | 0.00 | 1.000 | 0.00 | 0.00 |
| fixed | 10 | baseline | 10 | 0.984 | 0.63 | 1.000 | nan | nan |
| fixed | 10 | lore | 10 | 0.997 | 0.63 | 1.000 | 0.00 | 0.03 |
| fixed | 10 | trace | 10 | 0.998 | 0.62 | 1.000 | 0.00 | 0.04 |
| fixed | 10 | decoy | 10 | 0.984 | 0.64 | 0.999 | 0.00 | 0.04 |
| fixed | 10 | place | 10 | 0.987 | 0.62 | 1.000 | 0.00 | 0.03 |
| fixed | 10 | moon | 10 | 0.993 | 0.63 | 1.000 | 0.00 | 0.05 |
| fixed | 10 | scrambled | 10 | 0.983 | 0.63 | 1.000 | 0.00 | 0.04 |
| fixed | 30 | baseline | 10 | 0.984 | 0.12 | 0.999 | nan | nan |
| fixed | 30 | lore | 10 | 0.997 | 0.12 | 1.000 | 0.00 | 0.01 |
| fixed | 30 | trace | 10 | 0.998 | 0.11 | 1.000 | 0.00 | 0.01 |
| fixed | 30 | decoy | 10 | 0.984 | 0.11 | 0.999 | 0.00 | 0.01 |
| fixed | 30 | place | 10 | 0.987 | 0.11 | 1.000 | 0.00 | 0.01 |
| fixed | 30 | moon | 10 | 0.993 | 0.12 | 1.000 | 0.00 | 0.00 |
| fixed | 30 | scrambled | 10 | 0.983 | 0.12 | 1.000 | 0.00 | 0.00 |
| fixed | 100 | baseline | 10 | 0.984 | 0.00 | 0.999 | nan | nan |
| fixed | 100 | lore | 10 | 0.997 | 0.00 | 1.000 | 0.00 | 0.00 |
| fixed | 100 | trace | 10 | 0.998 | 0.00 | 1.000 | 0.00 | 0.00 |
| fixed | 100 | decoy | 10 | 0.984 | 0.00 | 0.999 | 0.00 | 0.00 |
| fixed | 100 | place | 10 | 0.987 | 0.00 | 1.000 | 0.00 | 0.00 |
| fixed | 100 | moon | 10 | 0.993 | 0.00 | 1.000 | 0.00 | 0.00 |
| fixed | 100 | scrambled | 10 | 0.983 | 0.00 | 1.000 | 0.00 | 0.00 |

