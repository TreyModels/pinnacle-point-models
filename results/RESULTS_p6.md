# Rev P6: Cape shellfish return corrected (1.5-4.5x), no nets, 16 draws, 1500 years

| arm | lev_coast | lev_inland | pop_coast | perform_coast | skills_pp_coast |
|---|---|---|---|---|---|
| none | 3.40 (+0.00 [+0.00,+0.00]) | 4.33 (+0.00 [+0.00,+0.00]) | 21.79 (+0.00 [+0.00,+0.00]) | 33.38 (+0.00 [+0.00,+0.00]) | 6.06 (+0.00 [+0.00,+0.00]) |
| s3.00_d0.0_live | 5.11 (+0.48 [-0.05,+1.01]) | 4.02 (+0.11 [-0.14,+0.36]) | 27.88 (+3.27 [+1.75,+4.80]) | 41.00 (+2.96 [+0.97,+4.94]) | 6.32 (+0.16 [-0.24,+0.56]) |
| s4.50_d0.0_live | 4.00 (+0.39 [-0.02,+0.81]) | 4.16 (-0.05 [-0.33,+0.23]) | 26.87 (+4.12 [+2.62,+5.61]) | 37.03 (+2.99 [+1.62,+4.35]) | 5.95 (+0.18 [-0.30,+0.66]) |
| s4.50_d1.0_live | 3.41 (-0.24 [-0.63,+0.14]) | 3.94 (-0.14 [-0.42,+0.14]) | 21.75 (-0.26 [-2.07,+1.56]) | 29.68 (-1.51 [-3.38,+0.36]) | 5.77 (-0.46 [-0.77,-0.15]) |
| s4.50_d1.0_yesterday | 4.20 (+0.14 [-0.33,+0.61]) | 3.64 (-0.11 [-0.34,+0.12]) | 24.56 (+1.60 [+0.37,+2.82]) | 34.21 (+0.47 [-1.03,+1.98]) | 5.68 (-0.11 [-0.64,+0.43]) |
| s4.50_d1.0_learned | 4.16 (+0.00 [-0.29,+0.30]) | 3.90 (-0.06 [-0.28,+0.16]) | 24.15 (+1.11 [-0.10,+2.32]) | 31.36 (-0.43 [-1.45,+0.58]) | 5.42 (-0.47 [-0.90,-0.05]) |
| s4.50_d1.0_perfect | 3.55 (+0.35 [-0.18,+0.89]) | 3.60 (-0.13 [-0.48,+0.22]) | 26.54 (+3.33 [+1.42,+5.24]) | 35.63 (+3.05 [+1.06,+5.03]) | 5.85 (+0.29 [-0.20,+0.78]) |

Cells: median; in brackets mean difference from no coastal food, same draw and seed [95% interval].

Provenance correction (19 Dec 2026): De Vynck et al. (2016), JHE 92:101–115, reported an overall sample return of 1,492 kcal/h ([DOI](https://doi.org/10.1016/j.jhevol.2016.01.008)). The later Cape resource-resilience study cites best-condition rates of approximately 3,400 kcal/h for men and 1,900 for women ([DOI](https://doi.org/10.1016/j.quascirev.2019.106041)). The simulated ratio swept 1.5–4.5 (rerun_s.json, series2.json); those multipliers are assumptions about inland relative return.
Daily food (share), 1 h walk, ratio 4.5: perfect +9.8%, yesterday-rule +4.2%, learned table +2.8%, live +2.7%. Ratio 3: perfect +3.8%, others ~0.
Band model, 16 draws: all notch effects within noise (+0.0 to +0.5). Headcount: shore live 3x +3.3, 4.5x +4.1; 1 h inland at 4.5x: perfect +3.3 (= shore), yesterday +1.6, learned +1.1, live -0.3.
Reading: a perfect forecaster gives an inland band the same headcount as living on the beach; learnable rules get a third to half of it. Notch gains need the 2x-net scale of food (P5: +1.3).
