# Rev P10: prophet model Monte Carlo, 3000 draws x 2000 years (paired with same-seed no-forecasting worlds)

## Regimes (share of draws; a draw can fall in more than one or none)

- no forecasting (prophet <5% of years): 23.0% (median band food gain 0.002)
- lone prophet (5-30% of years, prophet lasts >8 yrs): 11.5% (median band food gain 0.013)
- lasting office (>50% of years, office >12 yrs, wrong leader <10%): 49.4% (median band food gain 0.047)
- common lore (>20% of adults know it all, office <6 yrs): 3.5% (median band food gain 0.052)
- entrenched (wrong leader >20% of years when a forecaster exists): 19.8% (median band food gain 0.004)

Leader vs other women births per year (median ratio over draws with leaders): 1.23

## Spearman correlation of each outcome with each assumption

| assumption | prophet_share | office_tenure | tenure | succ_student | stuck | full_holders | food_gain | pop_gain | origins |
|---|---|---|---|---|---|---|---|---|---|
| s | +0.07 | -0.20 | -0.11 | +0.05 | -0.09 | +0.06 | +0.38 | +0.29 | +0.05 |
| f0 | +0.73 | -0.31 | +0.19 | -0.22 | -0.67 | +0.87 | +0.70 | +0.57 | -0.42 |
| rr | +0.48 | -0.22 | +0.01 | +0.23 | -0.05 | +0.24 | +0.26 | +0.19 | -0.11 |
| lore | +0.17 | -0.11 | -0.07 | -0.01 | -0.09 | +0.12 | +0.12 | +0.10 | -0.10 |
| lam | +0.09 | -0.06 | -0.04 | -0.04 | -0.05 | +0.06 | +0.06 | +0.05 | -0.11 |
| lore_decay | +0.03 | -0.04 | -0.01 | +0.02 | -0.00 | +0.02 | +0.04 | +0.03 | +0.00 |
| mix | -0.01 | -0.01 | -0.01 | +0.02 | +0.03 | -0.02 | -0.02 | -0.03 | +0.00 |
| delta | -0.07 | +0.54 | +0.26 | +0.10 | +0.16 | -0.03 | -0.03 | -0.06 | -0.01 |
| secret | -0.11 | +0.04 | -0.05 | -0.10 | +0.03 | +0.00 | -0.13 | -0.10 | +0.09 |
| ritual | +0.16 | -0.07 | +0.05 | -0.01 | -0.12 | +0.19 | +0.17 | +0.13 | -0.01 |
| tribute | -0.03 | -0.00 | -0.03 | +0.01 | +0.01 | -0.03 | -0.03 | +0.05 | +0.00 |
| n_init | +0.05 | -0.05 | -0.04 | +0.02 | -0.02 | +0.04 | +0.05 | +0.03 | +0.02 |
| beta | +0.07 | -0.07 | -0.01 | +0.18 | -0.06 | +0.06 | +0.08 | +0.09 | -0.04 |
| noise | -0.03 | +0.04 | +0.13 | -0.04 | +0.05 | -0.03 | -0.02 | +0.01 | +0.03 |
