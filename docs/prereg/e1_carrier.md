# E1 pre-registration: does bundling a frequent lunar practice with a rare survival rule rescue the rare rule?

Written 13 December 2026, before any outcome run. Code: `models/carrier/e1.py` (model, reuses `models/returncycle/p22.py`
unchanged), `models/carrier/mc_e1.py` (driver), `models/carrier/test_e1.py` (tests), `models/carrier/analyze_e1.py`
(analysis, written before the production output is read). Branch `e1-carrier`, cut from `p22-return-cycle`.
Smoke runs before this file: unit tests and timing cells at S = 2 and 3, R = 1 to 3000, 50 to 400 replicates, to check
speed and that survival is not trivially 0 or 1. Nothing was changed after seeing them except keeping all three severity
variants. None is in the production file.

## Question

P22 found that a rare-event ledger loses fidelity between events. Can a frequent, low-value practice (about every 2
weeks, earns no food) act as a carrier: each rehearsal also rehearses the whole package and so cuts its yearly copying
drift? How strong must that rehearsal-to-fidelity link be for the bundle to win on survival?

## Model (all of it; everything else is P22)

| Item | Value | Status |
|---|---|---|
| Rare rule | The P22 institution ledger: fidelity f per 25-year generation, cost kappa = 0.05 V per person-year | as P22 |
| Frequent practice | N = 26 rehearsals a year. Earns no food and no survival by itself | [A] |
| Link L | each rehearsal adds L to a divisor on yearly drift: drift is divided by m = 1 + L * N. So f_eff = 1 - (1 - f) / (1 + 26 L). L = 0 is the P22 unbundled rule | [A] functional form |
| Overhead | extra cost o per person-year (units of V), paid whether or not the event comes, on top of kappa | swept |
| Bundle arm | the P22 ledger at f_eff, paying kappa + o. Same learner, prior and decision rule. No learning multiplier | |
| Comparators | null, persistence, solo (as P22), and the unbundled rare rule (L = 0, kappa = 0.05, same f). The best comparator per cell is chosen by its mean among these four | |
| Scores | mean food (net of cost, units of V) and survival over 1,000 years (alive probability), as in P22 Amendment 1, same severity variants main (0.10 annual stake), mild (0.03), capped (loss at most 1.0 ln) | as P22 |
| Replicates | 400 per cell, same events and cues for all arms in a cell (paired) | |

## Grid

R: 1, 3, 10, 25, 50, 100, 150, 300, 600, 1000, 3000 years. S: 0.5, 1, 2, 3. tau: 2 (main), 0.5, 8. Learn age 15.
L: 0, 0.003, 0.01, 0.03, 0.1, 0.3, 1 (f_eff at f = 0.9 runs 0.9, 0.92, 0.93, 0.95, 0.97, 0.99, 0.996).
Base fidelity f: 0.8, 0.9 (main 0.9). Overhead o: 0, 0.025, 0.05, 0.10, 0.20 (main 0.05).
**Main setting**: f = 0.9, o = 0.05, tau = 2, severity main for the headline survival verdict, mild and capped reported beside it.

## Outputs

For each cell: bundle minus best comparator, for food and for survival, with 95% normal intervals on the paired difference
over replicates. Graded effects come first. Win = advantage at least 0.01 (V for food, probability for survival) with
lower 95% bound above 0. **Break-even link L\*** for each (R, S, f, o, severity): smallest grid L > 0 with a survival
win; interpolated in log L on the lower bound between that L and the one before (the one before is L = 0.003's
predecessor, which has no bundle benefit, so L* is reported as "at or below 0.003" if the first win is at 0.003, and
as "none up to 1" if there is none). L* is also reported for food. A cell where the unbundled rule already wins is
reported separately (the bundle must then beat it, not merely the others).
Also reported: survival gain of the bundle over the unbundled rule alone, and the bundle's share of the oracle.

## Verdict (descriptive, set now)

At the main setting, for cells with R at least 45 (long cycle):
1. **SUPPORTED**: at least one survival win, with L* at or below 0.1 (f_eff at most 0.97 at f = 0.9, a rehearsal link that
   removes about 70% of the drift), at the main overhead.
2. **WEAK**: survival wins exist only at L above 0.1.
3. **REJECTED**: no survival win at any L up to 1.
Food gets the same labels, reported second. The thresholds (0.01, L of 0.1, R of 45) are conventions, not theory.
Near-misses: every cell with a positive survival or food advantage and lower bound above 0 but advantage below 0.01, and
every cell with positive advantage whose interval includes 0, are listed. Variants (f = 0.8; o = 0.025, 0.10, 0.20;
tau = 0.5, 8; mild and capped severity) are reported, with how many S rows change their verdict.

## Known built-in assumptions (repeated in the results)

- The link form (drift divided by 1 + 26 L) is a typed-in assumption. L is the swept quantity, not a measured one.
- The practice carries no food. Any food it earned would only help the bundle.
- Survival at short and middle R is near 0 for every arm in the main severity, as in P22. That is the structure of that
  variant. Mild and capped variants show how far results depend on it.
- Persistence is told the last event for free (generous to the null, as in P22).

## Disclosure: ledger-decay fix taken from P22 (13 December 2026, before any E1 outcome run)

The P22 worktree fixed a bug in `ledger_run`: the ledger decay and drift over the gap between events was applied after
the decision instead of before it, so the ledger the decision used had not yet aged. The fix moves that block to the top of
the event loop (with a new P22 unit test). It is uncommitted in the P22 worktree. E1 copies the fixed `p22.py` and
`test_p22.py` unchanged, so E1 and P22 share one ledger. The smoke runs listed above used the unfixed code, and are
not used.
