# Festival v2 results: mixed coast, finding the date, status and inheritance

Pre-registration: `docs/prereg/festival2.md` (committed before the grid ran). Code: `models/festival/festival2.py`, `run_festival2.py`, `analyze_festival2.py`. Tables: `results/festival2/tables.md`. Raw worlds: `results/festival2/raw.jsonl.gz` (4,560 worlds; unzip to rerun the analysis). `models/festival/toy.py` is unchanged. Model years are not calibrated to real dates. All numbers are model outputs under assumed rules. Food comes from tides only. Nothing pays for meeting as such. There are no learning multipliers.

Bars below (0.1 food, 0.5 share, 0.1 correlation) are made-up descriptive marks. Effects and intervals come first.

## Short answer

- Counting pays only when the festival is big. Where the site reef holds 90% of the rich reef, a keeper who tallies moons adds 0.15 to 0.22 food per band-year (about 10%) over moon-shape reading. At 75% the gain is 0.03 to 0.06. At 34% to 50% it is zero or slightly negative.
- Counting persists once the festival exists. Level 3 is held by 67% to 96% of bands in the last century with a festival, against 10% to 81% without one. The gap is largest for child-and-person transmission (0.76 vs 0.10 at 75%). It does not die out completely without a festival in this model, because innovation is free and rust is slow (see limits).
- Guests attend (0.42 to 0.89 of them, rising with site share). Hosts with small reefs rarely do (0.17 to 0.22). The owner of the site is always there and cannot refuse visitors.
- Status persists strongly across generations, more for hosts than guests, and more with a tally object and with the best learner than with a person and a child.

## 1. Mixed coast: who attends, who eats

Festival on, start level 3, all four succession cells pooled. Guests without a festival eat 0.75 (the inland return over 3 days).

| Site share of rich reef | Guest attendance | Non-site host attendance | Share at the right tide | Food, guests | Food, hosts |
|---|---|---|---|---|---|
| 0.34 (equal) | 0.42 | 0.17 | 0.83 | 0.91 | 2.43 |
| 0.5 | 0.64 | 0.18 | 0.83 | 1.09 | 2.45 |
| 0.75 | 0.84 | 0.18 | 0.84 | 1.53 | 2.59 |
| 0.9 | 0.89 | 0.22 | 0.87 | 1.81 | 2.30 |

Guests earn more than at home at every site share. The more concentrated the rich reef, the more guests come and the more they earn. Hosts with small reefs have home food that beats the walk. At 90% the site owner's food falls (2.59 to 2.30) because 10 or so bands crowd its reef. That is the cost of hosting.

## 2. Does counting pay for itself?

Food gain per band-year, festival on, same seed and tide years, 95% intervals. Cap 1 is moon shape only. Cap 2 adds day counting. Level 3 adds the moon tally.

| Site share | Cap 1 food | Level 2 minus level 1 | Level 3, child, person | child, object | best, person | best, object |
|---|---|---|---|---|---|---|
| 0.34 | 1.29 | 0.019 [0.013, 0.025] | 0.012 [0.006, 0.018] | -0.001 [-0.005, 0.004] | 0.004 [0.000, 0.009] | -0.009 [-0.014, -0.005] |
| 0.5 | 1.48 | -0.003 [-0.012, 0.005] | -0.014 [-0.022, -0.006] | -0.059 [-0.068, -0.050] | -0.033 [-0.042, -0.026] | -0.078 [-0.085, -0.071] |
| 0.75 | 1.75 | 0.016 [0.004, 0.030] | 0.058 [0.046, 0.071] | 0.046 [0.038, 0.055] | 0.050 [0.041, 0.059] | 0.030 [0.022, 0.038] |
| 0.9 | 1.74 | 0.006 [-0.008, 0.021] | 0.154 [0.142, 0.165] | 0.218 [0.208, 0.230] | 0.161 [0.149, 0.172] | 0.224 [0.214, 0.235] |

- Right-tide share rises from 0.37 (moon shape) to 0.44 (day count) to 0.72 to 0.95 (tally). The day count alone adds almost nothing. The season cue still leaves the wrong spring chosen about half the time. The tally is what finds the big tide.
- Best-and-object bands hit the right tide 93% to 95% of the time, child-and-person bands 72% to 78%.
- Gains are small at 34% to 50% site share. Two reasons. The festival is a weak windfall there, so being on time is worth little. And better timing packs more bands on the site reef in one window, so each eats less. The negative values at 50% are real in this model: the keeper's time cost plus crowding outweighs the better date. Near-miss: child-and-person at 34% (0.012, interval above 0, but under the 0.1 bar).
- Guests alone gain more than the band average: 0.09 (child, person) and 0.08 (best, object) at 75%, 0.20 and 0.29 at 90%.
- Verdict (descriptive, bar 0.1 food): counting pays at a 90% site share, does not clear the bar at 75% or below.
- Sensitivity at 75%: the gain stays positive for child-and-person in every variant (0.014 to 0.080). It is largest with a sharper season cue (0.078) and short walks (0.080), smallest with 2-day walks (0.014). With a vague season cue (sd 20 days) best-and-object falls to -0.003 [-0.011, 0.005]. Cost differences are not swept.

## 3. Does counting persist?

Share of bands holding the tally (level 3) in the last 100 years, starting at level 3. Festival on vs off (counting has no job, the P20 situation).

| Site share | Child, person | Child, object | Best, person | Best, object |
|---|---|---|---|---|
| 0.75, festival on | 0.76 [0.75, 0.77] | 0.89 [0.88, 0.89] | 0.85 [0.84, 0.86] | 0.96 [0.95, 0.96] |
| festival off | 0.10 [0.07, 0.12] | 0.55 [0.51, 0.58] | 0.37 [0.34, 0.41] | 0.81 [0.80, 0.83] |
| 0.34, festival on | 0.67 | 0.85 | 0.79 | 0.94 |

- With a festival, the tally persists in every cell, even at a 34% site share where it earns almost nothing. The reason is not payoff. It is that bands who meet at the gathering lift each other's level (0.3 per year), and followers who copy a date meet the keeper there. The festival works as a school.
- Without a festival, the tally falls to 0.10 under the weakest rule. It does not fully die. With an object and a best learner, 0.81 of bands still hold it. That is because innovation and transmission in this model are free and rust is slow. So the contrast with P20 is graded, not all-or-none.
- From level 1 (emergence), the end state matches the start-at-3 numbers to within 0.04 in every cell. Counting arises by innovation (0.004 per band-year) and stays.
- Sensitivity: weak co-presence pooling (0.1) cuts child-and-person to 0.44 [0.40, 0.47]. Strong pooling (0.5) lifts it to 0.84. Pooling at the gathering is the main driver of persistence here, so it matters.

## 4. Status and inheritance

Keeper status = mean number of bands following a keeper's date during their tenure. Correlation between a keeper and the next keeper in the same band, pooled over 50%, 75% and 90% site shares and 60 seeds per cell. Bootstrap intervals over seeds are within +-0.03.

| Rule, mode | Hosts | Guests |
|---|---|---|
| child, person | 0.70 | 0.52 |
| child, object | 0.75 | 0.70 |
| best learner, person | 0.73 | 0.58 |
| best learner, object | 0.84 | 0.78 |

- Pooled: best learner 0.78 vs child 0.73 (hosts) and 0.69 vs 0.62 (guests). Object 0.79 vs person 0.71 (hosts) and 0.74 vs 0.55 (guests). The object matters more than the succession rule, and most for guests.
- Hosts beat guests under every rule. The gap is largest for child-and-person (0.18) and smallest for child-and-object (0.05).
- Block (25-year) correlations, all cells pooled: followers 0.76 for hosts, 0.68 for guests. Food (the emergent host status) 0.49 for hosts, 0.38 for guests.
- Host-to-host persistence per generation is 0.83 to 0.84 at the main inheritance rate (0.8). This is mostly typed in. At 0.5 it is 0.71 and at 0.95 it is 0.95. The emergent food correlation among hosts moves from -0.10 [-0.14, -0.06] at 0.5 to 0.44 [0.39, 0.49] at 0.95. Reading: host wealth persists only as far as the inheritance rule says it does.
- The top band holds 8.1 to 9.0 followers on average (out of 11 possible). Prestige is concentrated in one band whichever rule is used. The follower rule (copy a better-fed band, no return for the leader) makes leaders sticky. This is a model feature, not a finding about real societies.

## What to treat with care

- Keeper-status correlations are high partly because followers stay with a band until a better-fed one appears. With a copy probability of 0.25 and a 0.1 margin, ties are sticky. Not swept.
- Host persistence is mostly the inheritance rate. Food-rank correlation is the emergent part.
- The tally error factor (0.25), the transmission rates (0.6, 0.5, 0.85), the sudden death rate (0.25) and the follower rule are assumptions. Sensitivity runs (K, sudden death, q, season cue, walk, pooling, inheritance) are in `tables.md`. The cost of counting (1 and 2 days) and the copy rule were not swept.
- Only the big annual tide is modeled. There is no second window, so food is lower than in the toy.
- Skills other than the date count (the toy's 20 skills) are not modeled here. The comparison is about the count only.
- Smoke runs of 4 seeds were made before the pre-registration. No parameters were changed afterward. The runner got one fix (a process-pool detail) after the pre-registration commit.
- No reversals of the pre-registered directions were hidden. Near-misses are listed in section 2.
