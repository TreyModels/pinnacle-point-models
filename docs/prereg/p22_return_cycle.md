# P22 pre-registration: does an institution only pay when the return cycle is long or the signal is noisy?

Written 13 December 2026, before any production run. Code: `models/returncycle/p22.py` (model),
`models/returncycle/mc_p22.py` (driver), `models/returncycle/test_p22.py` (unit tests), `models/returncycle/analyze_p22.py`
(analysis, written after this file and before the production output is read). Smoke runs made before this file are listed
at the end.

## Why

`results/RESULTS_review_reruns.md` found that a tide calendar earns about a quarter of its assumed value at 3x and less
than repeating yesterday at 4.5x. P19 to P21 each had one positive institutional result that rested on one typed-in
assumption. This model removes the typed-in pay-off. The tide is one point on a map, not the premise.

## Hypothesis

An institution (teaching, ritual, external marks, a shared rule) earns its keep over (a) a persistence baseline and
(b) solo trial-and-error learning only when the return cycle R is longer than a human lifetime, or when the signal is too
noisy for one person to learn it in a productive life.

## Model (all of it)

| Item | Value | Status |
|---|---|---|
| Event | recurs every R years, regularly. Hidden state Y = 1 ("on") with base rate B = 0.30 | [A] |
| Environment memory | Y repeats the last event with probability phi = exp(-R / tau), else is redrawn (Bernoulli B). Main tau = 2 years | [A], the key persistence assumption, swept |
| Cue | X ~ Normal(S (Y - 0.5), 1) before each event. S is d-prime. Swept | swept |
| Pay-off | act when Y = 1: +g. Act when Y = 0: -0.5 g. Do nothing: 0. g = R / B, so a forecaster who knew each event in advance earns exactly 1 per year (V = 1) at every R. Pay-off is earned from simulated events and is never typed in | [A] equal annual stake at every R |
| People | live 60 years, productive 15 to 60. Pay-off is counted over productive person-years, spread evenly over ages 15 to 60 | [A] |
| Persistence arm | act if the last event was on. At any R it is told the last event's result for free, even when nobody alive lived through it (this favours the non-institutional side at long R) | [A] generous to the null |
| Null floor | never act (0). A solo learner can always choose to do nothing, so it is part of "the best non-institutional arm" | |
| Solo arm | each person is a Bayesian plug-in learner: Beta-style base rate (prior weight 2 events at 0.30), class means with a one-event prior at 0, unit noise known. They act when posterior odds of "on" exceed 0.5. They learn only from events they lived through from age 15 (sensitivity: age 5), nothing from others. No learning multiplier | [A] stated learner |
| Institution arm | a ledger of every past event (counts and class means of the cue). Each generation (25 years) it keeps a share f of its weight (fidelity) and its class means take a random-walk step with variance (1 - f)^2. Steady drift error is about (1 - f) / 2 in cue-sd squared. Everyone acts on the ledger. Same learner, same prior, same decision rule. No learning multiplier | [A] |
| Institution cost | kappa per person-year in units of V (time and food together, half each), paid every year whether the event comes or not, taken off the institution's net pay-off. Main kappa = 0.05 V | [A] |
| Oracle | knows the cue rule. A reference, not an arm | |
| Time | 900 years or 36 cycles, whichever is longer; the last 40% of events are scored (the institution has had at least 60% of the run to build its ledger). Same events and cues in every arm and every cell of a given R (paired) | |
| Replicates | 400 per cell | |

## Grid

R: 0.04, 0.5, 1, 2, 3, 5, 7, 10, 15, 25, 35, 50, 70, 100, 150, 300 years (16). S: 0.25, 0.5, 0.75, 1, 1.5, 2, 3, 5 (8).
Fidelity f: 0.5, 0.7, 0.8, 0.9, 0.95, 0.99. Cost kappa (taken off after the run, so it costs nothing to sweep): 0.01, 0.025,
0.05, 0.10, 0.20, 0.40.
Main setting (the "realistic" point): f = 0.9, kappa = 0.05, tau = 2, learn age 15.
Pre-registered world checks (full grids): tau = 0.5 and 8; solo learning from age 5.

## Outputs

Net pay-off per person per year (units of V) of null, persistence, solo, institution (for each f and kappa), and the
institution's advantage = institution net minus the best non-institutional arm. The best non-institutional arm is chosen
per cell by its mean over replicates among null, persistence and solo. 95% intervals are normal intervals on the
paired difference over replicates.

Definitions fixed now:
- **Win**: advantage at least 0.01 V and lower 95% bound above 0.
- **Solo-hard cell**: the solo learners aged 33 to 37 (about 20 years of experience) earn less than 80% of the oracle's
  gross pay-off (ratio of replicate means, in the main setting with learning from 15).
- **Short R** is R of 3 years or less. **High S** is S of 3 or more. **Long cycle** is R of 45 years or more
  (one productive lifetime).
- **Tide point**: R = 0.04, S = 3. Labelled points from the literature are placed by hand in the results file with
  sources, and each placement is marked [A] where S is a judgement.
- **Boundary** R*(S): for each S, the smallest grid R with a win, interpolated in log R on the lower 95% bound between
  that R and the one before. If the first win is at R = 0.04 or no win exists, it is reported as censored. The S edge
  S*(R) is the largest S with a win at each R, on the grid.

## Pass and fail

At the main setting:

1. **SUPPORTED**: there is at least one win; every win cell is either a long cycle (R >= 45) or a solo-hard cell;
   there is no win at the tide point; there is no win at short R with high S.
2. **REJECTED** if any of: no win anywhere at the main setting (the institution never wins at realistic cost and
   fidelity); a win at the tide point; a win at short R with high S.
3. **MIXED** (neither): wins exist, none at the tide point or at short R with high S, but some win cells are neither
   long-cycle nor solo-hard. Those cells are listed, and the actual boundary is reported.

The boundary is reported whichever way it falls.

## Dependence on one assumption (pre-registered check)

Rerun the boundary with kappa halved (0.025) and doubled (0.10), and with f = 0.8 and f = 0.99. Also with tau = 0.5 and 8
and with solo learning from age 5. For each variant report R*(S) and the verdict above. **The boundary "moves" if,
for any S where the main setting has a win, R*(S) changes by more than a factor of 2 (up or down), or a win appears
or disappears.** Say in the results how many of the S rows move. A verdict that changes under any variant is reported
as assumption-dependent.

## Not in the pre-registration (will be labelled post hoc in the results)

Any cut of the output not listed above; the reading of why the boundary sits where it does; the placement of the
literature points on S.

## Known built-in assumptions (to be repeated in the results)

- The persistence arm's quality is set by the environment memory tau, which is typed in. At short R it can be close
  to a perfect forecaster. How good "tomorrow like today" is at each R is a world assumption, not a result.
- Pay-off per event is scaled so every R has the same annual stake. Cost is a share of that stake.
- Fidelity acts as memory loss plus drift in a single ledger. An institution that stores the rule and not the data
  would behave differently.
- Events recur on a regular schedule and are all observed after they happen, whether or not the person acted.

## Smoke runs before this file (disclosed)

Unit tests and four timing cells at S = 1, 200 replicates, R = 0.04, 1, 10 and 300, f from 0.5 to 0.99. Seen:
persistence near 0.97 at R = 0.04 (tau = 2), solo learners fast at R = 0.04 and not at 300, ledger close to oracle at
f = 0.99. Nothing was changed after seeing them. None is in the production file.
