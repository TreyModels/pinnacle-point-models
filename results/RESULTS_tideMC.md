# Tide-knowledge ABM: Monte Carlo (rev T2b, ritual as mnemonic, one draw per belief)
100 paired draws (ritual possible / impossible, same seed), 4000 years each

Physics check, default world (share of visits paying, perfect knowledge; inland = r_in):
--- 0.30, --T 0.30, -Q- 0.30, -QT 0.45, -D- 0.30, -DT 0.53, S-- 0.30, S-T 0.32, SQ- 0.30, SQT 0.46, SD- 0.30, SDT 0.53

| outcome (ritual impossible) | p10 | median | p90 |
|---|---|---|---|
| map | 0 | 0.0043 | 0.0448 |
| moon | 0.00625 | 0.0394 | 0.143 |
| time | 0.00945 | 0.0609 | 0.199 |
| season | 0.014 | 0.0662 | 0.173 |
| eff | 0.275 | 0.405 | 0.549 |
| held_map | 0 | 0 | 0 |
| coll_map | 0 | 0 | 0 |
| deep_origins | 1 | 7 | 21 |
| deep_losses | 0 | 8.5 | 23 |
| ritual | 0 | 0 | 0 |

| outcome (ritual possible) | p10 | median | p90 |
|---|---|---|---|
| map | 0 | 0.00522 | 0.105 |
| moon | 0.00779 | 0.0383 | 0.205 |
| time | 0.0106 | 0.0607 | 0.25 |
| season | 0.0149 | 0.0605 | 0.173 |
| eff | 0.276 | 0.404 | 0.549 |
| held_map | 0 | 0 | 0.00313 |
| coll_map | 0 | 0 | 0 |
| deep_origins | 1 | 5.5 | 23.1 |
| deep_losses | 0 | 5.5 | 25.1 |
| ritual | 0.000366 | 0.00603 | 0.152 |

## Paired ritual effect (possible minus impossible)
- map: mean +0.0221 [+0.0021, +0.0422]; better in 51/100 draws, worse in 41
- eff: mean +0.0049 [+0.0000, +0.0097]; better in 49/100 draws, worse in 51
- held_map: mean +0.0172 [-0.0029, +0.0372]; better in 7/100 draws, worse in 4
- deep_origins: mean -0.3100 [-1.1748, +0.5548]; better in 35/100 draws, worse in 48
- deep_losses: mean -0.2800 [-1.1849, +0.6249]; better in 35/100 draws, worse in 47
- ritual share reached (possible runs): median 0.006, >0.5 in 3/100

## Sensitivity: Spearman rho, parameter vs outcome (ritual impossible runs; last column = paired ritual effect on map)
| param | map | eff | held_map | coll_map | deep_origins | deep_losses | ritual dMap |
|---|---|---|---|---|---|---|---|
| mu | 0.75 | -0.06 | -0.07 | -0.03 | -0.62 | -0.63 | 0.13 |
| Ttrial | 0.01 | 0.06 | -0.03 | -0.05 | -0.06 | 0.02 | 0.18 |
| lam | -0.05 | 0.24 | 0.24 | 0.19 | 0.15 | 0.16 | -0.01 |
| phi | 0.44 | -0.13 | 0.11 | 0.05 | -0.41 | -0.36 | 0.16 |
| w | -0.08 | 0.11 | 0.10 | 0.05 | 0.15 | 0.16 | 0.14 |
| beta | -0.01 | -0.08 | -0.02 | -0.07 | -0.12 | -0.13 | 0.11 |
| v | -0.24 | 0.06 | -0.05 | -0.07 | 0.27 | 0.26 | -0.15 |
| mig | 0.35 | 0.20 | 0.00 | -0.02 | -0.11 | -0.14 | -0.00 |
| N | 0.09 | -0.03 | 0.01 | -0.02 | -0.23 | -0.25 | -0.04 |
| coast | -0.28 | 0.13 | -0.17 | -0.16 | 0.17 | 0.19 | 0.06 |
| r_in | -0.14 | 0.94 | -0.06 | -0.04 | 0.03 | 0.03 | -0.00 |
| thr | 0.34 | 0.20 | 0.11 | 0.07 | -0.18 | -0.21 | 0.05 |
| slh | 0.19 | -0.08 | -0.00 | -0.00 | -0.20 | -0.22 | 0.17 |
| rho | -0.04 | 0.10 | -0.10 | -0.12 | 0.04 | 0.05 | 0.27 |
| c | 0.03 | 0.21 | -0.10 | -0.07 | -0.09 | -0.05 | 0.05 |
| mur | -0.14 | 0.03 | -0.01 | -0.09 | 0.03 | 0.03 | 0.13 |

|rho| above ~0.20 is beyond noise for n=100.
Post-hoc story check (ritual impossible): 0/100 draws fit
Post-hoc story check (ritual possible): 2/100 draws fit
