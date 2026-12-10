# Rev B2: Henrich vs Hidalgo, 100 draws x 3 arms, 2500 years
lev_coast            median none 1.89 food 3.65 food+nut 4.00 | food-none +1.50 [+1.25,+1.76] | nut-food +0.36 [+0.20,+0.53]
lev_inland           median none 1.58 food 1.60 food+nut 1.67 | food-none -0.07 [-0.17,+0.03] | nut-food +0.05 [-0.05,+0.15]
pop_coast            median none 16.96 food 34.82 food+nut 36.87 | food-none +17.80 [+16.27,+19.33] | nut-food +0.43 [+0.20,+0.66]
perform_coast        median none 7.87 food 13.61 food+nut 15.12 | food-none +5.08 [+4.15,+6.02] | nut-food +1.49 [+0.88,+2.10]
redund_coast         median none 3.00 food 4.95 food+nut 5.00 | food-none +2.11 [+1.63,+2.59] | nut-food +0.14 [-0.12,+0.40]
people_per_notch     median none 1.03 food 1.58 food+nut 1.63 | food-none +0.47 [+0.38,+0.56] | nut-food +0.08 [+0.04,+0.13]
skills_pp_coast      median none 3.28 food 3.26 food+nut 3.28 | food-none +0.30 [+0.14,+0.47] | nut-food +0.00 [-0.00,+0.00]
prof_coast           median none 0.77 food 0.81 food+nut 0.88 | food-none +0.08 [+0.04,+0.11] | nut-food +0.06 [+0.04,+0.08]
known_only_pp_coast  median none 0.18 food 0.30 food+nut 0.10 | food-none +0.10 [-0.04,+0.24] | nut-food -0.24 [-0.33,-0.15]
notch_losses         median none 236.50 food 282.00 food+nut 282.50 | food-none +56.58 [+24.42,+88.74] | nut-food +3.50 [-26.10,+33.10]

Spearman rho: parameter vs complexity (notch level) and vs the windfall gain; |rho|>~0.20 beyond noise
| param | level, no windfall (all bands) | level, coast with food | food gain | nutrition gain |
|---|---|---|---|---|
| N0 | 0.36 | 0.22 | -0.22 | 0.04 |
| pbest | 0.10 | 0.22 | 0.35 | -0.17 |
| loss | -0.54 | -0.57 | -0.28 | 0.09 |
| sig | 0.05 | 0.06 | 0.14 | -0.05 |
| C | 0.33 | 0.46 | 0.32 | 0.19 |
| q | 0.12 | 0.11 | 0.00 | 0.24 |
| head | 0.43 | 0.43 | 0.16 | 0.14 |
| prac | 0.18 | 0.19 | 0.03 | 0.11 |
| alloc_admin | -0.01 | 0.10 | 0.15 | -0.25 |
| g | 0.14 | 0.07 | -0.19 | -0.27 |
| wf | -0.00 | 0.14 | 0.26 | -0.08 |
| mig | 0.11 | 0.02 | -0.23 | 0.04 |
| nut | -0.01 | 0.05 | -0.01 | 0.30 |
