# P22 results: does an institution only pay when the return cycle is long or the signal is noisy?

Pre-registration: `docs/prereg/p22_return_cycle.md` (committed before any production run; Amendment 1, survival score and ceiling check, also before). Code: `models/returncycle/`. Raw cells: `results/p22/p22_cells.jsonl` (608 cells, 400 replicates each). Full tables: `results/p22/tables.md` (graded map with effect sizes and 95% intervals for every cell, fidelity by cost slices, survival and growth maps). Picture: `results/p22/phase_map.png`. Labels: **[R]** result, **[A]** assumption, **[PH]** post hoc. Pay-off units: V, where a forecaster who knew every event in advance earns 1 per person-year. Thresholds (win = advantage of at least 0.01 V with lower bound above 0, R of 45, S of 3, the 80% line) are ours, not theory. Read them as descriptive.

## Verdict against the pre-set rules

**REJECTED [R], and also not the hypothesis as stated.** The institution never wins at the tide point (R 0.04, S 3: -0.18 V [-0.18, -0.18]) or at one year (migration, -0.04). But it wins at R of 2 to 3 years with high S (S 3: +0.04 to +0.07 V; S 5: +0.04 V), which the rules call a rejection. It wins in 75 of 152 cells. Nearly all wins at R below 45 are cells where solo learners are far from 80% of perfect, so the "or too noisy to learn alone" half holds. The "longer than a lifetime" half does not: the boundary is a few years, not 45.

## Where the boundary is [R]

Lower edge R*(S) in years (smallest R with a win): S 5: 1.5; S 3: 1.4; S 2: 1.3; S 1.5: 1.6; S 1: 2.4; S 0.75: 3.4; S 0.5: none; S 0.25: none. Below the edge persistence or solo learners are as good or better (persistence is best up to about 1 year; solo learners up to about 2). The advantage then grows with R: at S 3 it is +0.07 at R 3, +0.27 at R 10, +0.55 at R 25, +0.81 at R 50. Why: a person gets about 45/R events in a productive life, and the cue needs about ten to learn. A ledger pooled over generations does not have that limit. [PH reading]

Low S: at S 0.5 and below the institution does not win (no clear difference at R 5 to 50, p at R 7 and 10: +0.016 and +0.011, intervals include 0). Everyone fails to learn a cue that weak, and the cost is paid every year. Real but under the bar [R]: R 70, S 0.75 (+0.020 [-0.016, +0.056]); the same two R 7 and 10 cells at S 0.5. No cell has a lower bound above 0 with an advantage under 0.01.

## Cost, fidelity and other assumptions [R]

- Cost halved or doubled: the boundary moves by more than a factor of 2 in 0 of 6 rows (halved) and 1 of 6 (doubled, S 5: 1.5 to 5.2 years). Doubling cost removes the wins at R of 2 (the rule "short R, high S" then triggers only at R 3, S 3).
- Fidelity 0.8 and 0.99: 0 of 6 rows move. The verdict is the same.
- Not stable: **the environment memory tau (the persistence assumption).** tau 0.5 moves 3 of 6 rows (boundary falls to 0.8 to 1.5 years); tau 8 moves 4 of 6 (rises to 4 to 17 years for S below 2.5). Learning from age 5 instead of 15 moves 2 of 6 (S 3 and 5 boundaries rise to 5 and 12 years) and the verdict becomes MIXED: wins appear at R below 45 where solo learners reach 80%.
- So: **the boundary does not move with cost or fidelity but does move with how good persistence is and how early people start learning.** The most important built-in assumption is tau. [A]

## Where tides fall [R, with S an assumption]

Persistence earns 0.98 V and solo learners 0.86 V at R 0.04, S 3; the ledger 0.80 V before cost. The institution loses by 0.18 V at every f and cost tried. Seasonal migration (R 1, S 3): solo 0.83, institution 0.79 net, loses by 0.04. Tides sit where a person learns the cue within a few years and a "tomorrow like today" rule is nearly perfect. Persistence quality at short R is typed in through tau. [A]

## Literature points (food advantage, then survival advantage, main severity)

| Point | R, S | Food | Survival |
|---|---|---|---|
| Tides | 0.04, 3 | -0.18 | -0.01 |
| Seasonal migration | 1, 3 | -0.04 | -0.38 |
| El Nino, multi-year drought | 5, 0.75 | +0.08 W | 0 |
| Decadal flood | 25, 1 | +0.16 W | 0 |
| Great tsunami | 100, 2 | +0.48 W | +0.10 [0.07, 0.13] |
| Large volcanic event | 300, 1 | +0.03 (p, interval includes 0) | -0.05 |

R sources, **only seen as web-search summaries, not read in full** (the PMC paper on Simeulue was blocked): NOAA pages give El Nino as every 2 to 7 years (average 3 to 5); Jogan-type tsunamis on the Sendai coast about 500 to 1,000 years (several papers via summary); Simeulue smong tradition after the 1907 tsunami, about 7 deaths in 2004 out of roughly 78,000 to 83,000 (summaries of several sources; causation is believed, not settled); Pinnacle Point shellfish and spring tides (Marean and colleagues, Loftus and colleagues: summaries only). Nothing was **read** in full. S for each point is a judgement. [A] Seasonal migration at 1 year and decadal flood at 25 are my placements, not cited.

## Survival and growth [R; structure is assumed]

Same decisions scored on a band's food stock over 1,000 years with a starvation floor (Amendment 1). With an equal annual stake, an unprepared rare event is huge, so at R of 10 or more the null arm is almost always wiped out. Survival maps (main, mild, capped severities) are in `tables.md`.
- Survival verdict: main REJECTED (wins at R 2 to 3, S 3, 34 win cells); mild MIXED (44 cells); capped REJECTED (11 cells). The survival map is mostly S of 3 and above. At S below 2 the institution adds nothing because nobody can read the cue, and survival is 0 for everyone at long R in the main severity.
- Survival and food differ at the great tsunami point: food +0.48, survival +0.10 [0.07, 0.13]. At the volcanic point food is a weak win and survival is worse (-0.05) because the institution's cost lowers growth and a decayed ledger acts wrongly. So the smong-style survival advantage appears for strong cues (S 2) and R of 100, not for weak cues.
- Do not read the survival map as a finding about rare events by itself: the severity is built in. [A]

## Ceiling at very long R [R, for the bug-fixed model]

Yes, there is a ceiling, and it is set by fidelity. Ledger gross share of the oracle at S 2: f 0.5: 0.40 at R 70, 0.01 at 150; f 0.8: 0.50 at 150, 0.29 at 300, 0.00 at 600; f 0.9: 0.58 at 300, 0.31 at 600, 0.00 at 1,000; f 0.95: 0.41 at 1,000, 0.00 at 3,000; f 0.99: 0.83 at 1,000 and 0.60 at 3,000, still a win. The edge is about R = 25 generations x (1 / (1 - f)) / few: the weight kept between events is f^(R/25). At high S the win window therefore runs from a few years to a few hundred years at f 0.9 and does not end at f 0.99 inside 3,000 years. This is built in by how fidelity is defined (memory loss per generation plus drift). [A] An institution that stores the rule rather than data would not decay this way.

## How the runs went

- 608 cells (19 R x 8 S x 4 settings), 400 replicates, 2 workers, nice 10, 5.6 minutes. Run on this Mac.
- **Disclosed bug [PH]**: the first production run applied the ledger's decay and drift after the decision instead of before it, so the last event kept full weight however long the gap. That erased any ceiling (f 0.5 still won at R 3,000). Found at the ceiling check, fixed in `ledger_run`, a unit test added, and the whole grid rerun. The first output was discarded. The verdict, the boundary and the cost and fidelity checks were unchanged apart from the ceiling and R above 300, where wins at S below 3 now stop (R 1,000 and 3,000 for S below 5).
- Smoke runs before pre-registration are listed in the pre-registration.

## Not tested

Institutions that store a rule rather than data; heterogeneous people; cue S that differs by person; costs that fall with scale; persistence defined as only what living people saw.
