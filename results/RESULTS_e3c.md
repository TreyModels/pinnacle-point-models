# E3c results: an epistemic niche ratchet on E3's opaque chain

Pre-registration: `docs/prereg/e3c_niche.md` (commit 02054a9, before any outcome run). Model: `models/opaque/e3c.py` (an
option layer on E3; defaults reproduce E3). Driver `mc_e3c.py`, analysis `analyze_e3c.py`. Raw worlds
`results/e3c/e3c_worlds.jsonl` (9,920 main worlds plus 720 post hoc fine-grid worlds). Tables: `results/e3c/tables.md`,
`summary.json`. Unit tests (5, all pass): the default run equals `e3.run` in 7 settings, and 10 or more stored E3 cells
reproduce. Run time: 20 minutes on 6 workers. Model years are not calibrated.

Labels: **[R]** result scored as pre-registered. **[A]** assumption built into the model. **[PH]** post hoc.

## Short answer

- **Traces lift the ceiling a lot. They do not make a ratchet.** Each world climbs to a level in about 100 years, then stays
  there for 2,000 years. Growth from years 501 to 1,000 to years 1,501 to 2,000 is 0 in every cell (intervals span 0).
  The level it climbs to depends on trace strength, and it jumps from about 5 to the cap of 10 between s = 0.5 and 0.65.
  **[R]**
- **Break-even trace strength for the measured 2 to 3.3x teaching boost to reach k = 6:** about **0.32 to 0.36** on the
  pre-registered measure (longest chain kept), and about **0.45 to 0.53** if "kept" means the level held at the end
  (years 1,801 to 2,000) **[PH]**. Strength 0.5 means a trace turns one hidden step into half a hidden step.
- **Shocks:** a crash or a trace wipe drops the held level to near 0 for a while, and it comes back. The end level
  after a shock is the same as without one in 38 of 40 cells (interval spans 0 or is exactly 0). Traces show no
  faster recovery. With full-strength traces (s = 0.8) recovery is complete. **[R]**
- **Wrong traces are the weak point.** At m = 2, s = 0.5, a trace that names the wrong step 10% of the time cuts the share of
  worlds keeping 6 or more from 1.00 to 0.68. At 50% wrong, traces are worth nothing. **[R]**
- The whole result depends on one assumption: a newcomer cannot learn the recipe by stages. With a ladder the cap of 10 is
  reached with no traces at all. **[A]**

## What the model does

E3's band (25 people, five settings a step, one right, no signal on which step failed, 12 attempts a year, teaching boost m
for up to three learners per holder) now starts with a one-step recipe. Each holder of the top recipe has a 0.2% chance a year
of finding the next step. A newcomer must learn the top recipe from scratch, and the search grows five-fold per step. A person
who already holds the lower steps only searches the new one. A learner who spends five years of the recipe's payoff without
success falls back to the next recipe down. A recipe with L steps pays 20 x (1 + 0.2 (L - 1)) days a year. Traces: a holder
leaves a trace of a step (2 days), a right trace turns that step into (1 - s) of a hidden step for a learner, a wrong trace into
(1 + s). Unused traces decay. Only earned payoffs are counted: traces pay nothing themselves. All of this is typed in. **[A]**

## Effect sizes

**Longest chain kept (K_kept = the largest level that at least half of the band holds for 100 years in a row), mean of 60 worlds.
[R]**

| m \ s | 0 | 0.2 | 0.3 | 0.4 | 0.5 | 0.65 | 0.8 |
|---|---|---|---|---|---|---|---|
| 1 | 3.00 | 3.97 | 4.33 | 4.97 | 6.18 | 9.42 | 10.00 |
| 2 | 3.13 | 4.10 | 4.97 | 6.02 | 7.10 | 10.00 | 10.00 |
| 3 | 3.98 | 4.98 | 5.22 | 6.23 | 7.90 | 10.00 | 10.00 |
| 5 | 4.02 | 5.07 | 6.00 | 6.97 | 8.52 | 10.00 | 10.00 |

Niche effect (K_kept at s minus K_kept at s = 0, bootstrap 95%), m = 2: s = 0.3 +1.83 (1.68 to 1.95); s = 0.5 +3.97 (3.85 to
4.08); s = 0.8 +6.87 (6.77 to 6.95). At m = 3: +1.23 (1.13 to 1.35), +3.92 (3.83 to 4.00), +6.02 (6.00 to 6.05). Without
traces, teaching alone gives K_kept 3.0 at m = 1 and 4.0 at m = 3 to 5, which matches E3 (about four hidden steps).

**K_kept is generous.** It takes the best 100-year stretch. The band starts with adults who climb one cheap step at a time,
and that run-up holds high levels for a while even with no traces. The level a band holds in the last 200 years is lower.
Mean level held in years 1,801 to 2,000 (plateau, main grid) **[PH]**:

| m \ s | 0 | 0.3 | 0.4 | 0.5 | 0.65 |
|---|---|---|---|---|---|
| 1 | 1.99 | 2.63 | 3.13 | 3.84 | 9.29 |
| 2 | 2.01 | 3.30 | 3.76 | 5.31 | 10.00 |
| 3 | 2.28 | 3.45 | 4.27 | 6.59 | 10.00 |
| 5 | 2.68 | 3.76 | 4.72 | 8.08 | 10.00 |

At s = 0 the plateau is 2 to 2.7, below E3's four, because upgraders and fallbacks cost the band here. Teaching raises the
plateau slowly (2.0 to 2.7 for m = 1 to 5). A trace of strength 0.5 does more than any measured teaching boost. I read the plateau as
the better "kept" measure and K_kept as the pre-registered one. Both are reported.

## Ratchet, ceiling or collapse [R]

- **Ceiling.** Growth in K_half (mean 1,501 to 2,000 minus 501 to 1,000) at m = 2: s = 0, +0.09 (-0.10 to +0.29); s = 0.5,
  -0.15 (-0.41 to +0.11); s = 0.8, 0.00. The one interval above 0 or below 0 is m = 5, s = 0.5, -0.12 (-0.23 to -0.01),
  a slight fall. By 250-year bins the level is flat after the first 250 years.
- **Cliff to the cap.** For m = 2 or 3, s = 0.65 gives the cap of 10 in all 60 worlds. s = 0.5 gives 5.3 (m = 2) or 6.6 (m = 3).
  Because hidden steps count (1 - s) each, 10 steps at s = 0.65 leave 3.5 hidden steps, inside what teaching can carry.
  This is E3's cliff, moved out by the traces.
- **Speed.** Worlds first reach a level of 6 in a median of 90 to 120 years, whether or not they have traces (it is a run-up).
  The ratchet's growth is a one-time climb, not a trend over generations. **[PH]**
- **Why no ratchet:** a ratchet needs each generation to gain something the last could not. Here the cost of the next step
  is the same for every generation, and the traces for old steps are re-made as fast as they decay (see below), so nothing
  accumulates. A different model, with traces that get richer with age, could differ. **[A]**

## Break-even trace strength s* (half of worlds reach 6 or more)

| m | s* on K_kept (interval) | s* on plateau, years 1,801 to 2,000 [PH] |
|---|---|---|
| 1 (no teaching boost) | 0.45 (0.44 to 0.46) | 0.57 |
| 2 | 0.36 (0.35 to 0.37) | 0.53 (0.50 to 0.55) |
| 2.5 | 0.35 | 0.51 |
| 3 | 0.33 (0.32 to 0.33) | 0.46 (0.44 to 0.47) |
| 3.3 (upper measured) | 0.32 | about 0.45 (not run on the plateau grid) |
| 5 | 0.25 | 0.44 |

The intervals are narrow because the share flips from near 0 to near 1 within 0.1 of trace strength (a cliff). Read the
real uncertainty as the grid step (0.02 to 0.1) plus the model choices below. Near-miss: at m = 2, s = 0.34, 13% keep 6;
at s = 0.38, 95%. So the measured range 2 to 3.3 needs s of about 0.35 to hold 6 for 100 years, and about 0.5 to hold
6 at the end.

## Decay, noise and cost

- **Decay does not matter.** Decay rates from 0 to 1 a year give the same share and level (m = 2, s = 0.5: 1.00 and 7.0 to 7.1
  at every rate). Learners are almost always present and holders re-make a lost trace within about two years. This is
  a model choice (p = 0.5 a year, 2 days). A model where traces are slow or costly to re-make would show decay. **[R]/[A]**
- **Noise matters.** Share of worlds keeping 6 or more, m = 2 / m = 3, s = 0.5: noise 0, 1.00 / 1.00; 0.1, 0.68 / 0.75;
  0.25, 0.17 / 0.40; 0.5, 0.00 / 0.10. At noise 0.5 the mean K_kept (3.35 at m = 2) is no better than no traces (3.13). A
  wrong trace that learners use is renewed by that use, so it can stay. **[R]**
- **Cost.** Trace making costs 24 to 540 traces over 2,000 years per world. At 0, 2 or 10 days each, net food per person is
  the same to the first decimal (m = 2, s = 0.5: 19.78, 19.78, 19.77, against 12.06 with no traces). Net food rises mostly
  because higher levels pay more (g = 0.2). Trace making is a fixed policy, so cost never changes behavior. **[A]**

## Shocks at year 1,000 [R]

Crash (50%, 80% or 90% of people lost, slots refill as novices at 10% a year), trace wipe, and crash 80% plus wipe. "Lost
contact" is modelled as losing the traces and places, because the model has one band. 40 worlds per cell, paired with the same
seeds without a shock.

- The held level falls to near 0 right after crashes (lowest decade mean 0.0 to 0.3) and to 0.0 to 1.1 after a wipe at s = 0 to 0.5.
  It recovers within centuries. At s = 0.8 the cap holds: lowest decade mean 8.6 to 10.0.
- End level against control (paired, bootstrap): 38 of 40 cells have an interval spanning 0 or exactly 0. Two cells have an interval below 0:
  crash 80%, m = 2, s = 0.3: -0.79 (-1.40 to -0.14), and wipe, m = 2, s = 0.3: -0.53 (-1.02 to -0.04). With 40 cells these
  can be chance. Nothing is above 0.
- Collapse (end level 2 or more below the pre-shock level) happens in 5% to 33% of worlds at s = 0 to 0.5, but the control
  worlds (no shock) show 5% to 25%: ordinary fluctuation causes most of it. Largest gap: crash 80%, m = 2, s = 0.3,
  0.33 (0.20 to 0.48) against 0.12 (0.05 to 0.26). Near-miss, not clear.
- Traces do not make recovery visibly better at lower strengths, and wiping the traces does not clearly hurt, since a band
  that holds the recipe re-makes them. A wipe at the same time as a crash removes both the teachers and the aid. Even
  then s = 0.8 recovers fully. **[R]**

## Sensitivity (m = 2 / 3, K_kept niche effect at s = 0.5 against s = 0)

Main: +3.95 / +3.93. V = 4: +4.92 / +5.00. V = 6: +3.15 / +4.05. 6 attempts a year: +2.98 / +3.27. W = 2 or 10, f = 0 or 4, g = 0
or 0.5, no fallback: +3.4 to +4.0 (W = 10 equals f = 0, and W = 2 equals f = 4, because only the ratio W / (1 + f) matters). Innovation
0.05% a year: +3.45 / +4.00; 0.8% a year: +5.85 / +6.08 (innovation that is fast pushes the no-trace band to overreach and fall
back, level 0.8 / 1.75). The sign never changes. **Ladder control: K_kept = 10 at s = 0 and s = 0.5.** If newcomers could climb one
step at a time, no trace or teaching boost would be needed. The whole effect is the cost of opacity, which traces reduce.

## Near-misses

- m = 2, s = 0.5: share with plateau 6 or more is 0.37 (not half), while K_kept 6 or more is 1.00. Which measure is "kept" decides.
- m = 2.5, s = 0.5: plateau share 0.47, just under half.
- Wrong-trace rate 0.1 at s = 0.8: 0.68 to 0.78, down from 1.00. A 10% error rate costs a fifth to a third of worlds.
- Two shock cells at s = 0.3 with a negative interval (above).

## Assumptions that move results

- **No staged learning of the top recipe** (opacity). The ladder control removes the effect. **[A]**
- Trace strength as a share of a step, applied to every learner who uses the trace. No measured value. The brief's "learned at lower
  cost" is the same thing, but I do not know a real s. **[A]**
- Traces re-made at 0.5 a year by a holder who holds the step. This makes decay irrelevant. **[A]**
- Fallback after a failed budget, innovation rate, and payoff growth (g = 0.2). Tested one at a time. **[A]**
- Teaching is free and perfect fidelity (E3). Morgan's gain fell along chains, which would raise the break-even s. **[A]**
- A wipe is not a real loss of contact with other bands. No second band is modelled. **[A]**
- K_kept counts a run-up with founders as "kept". See the plateau. **[PH]**

## What would change this

- A measured trace effect on an opaque, multi-step task with delayed feedback. The number to find is s: how much of a hidden
  step a tally, template or marked object removes. P21b found marks help only if they name the cue, and that a minority of
  informative marks is enough. E3c adds that wrong marks cost more than missing ones.
- Evidence that Middle Stone Age procedures could be learned by stages.

## Sources

Read in full: Morgan et al. 2015 and Cataldo et al. 2018 (the numbers in `RESULTS_e3.md`). Not read in full: Frank et al. 2008,
Cognition 108:819 (abstract-level, through search summaries only; a dispute over the Pirahã finding exists) and Dehaene and Cohen 2007,
Neuron 56 (search-excerpt level only). I could not open d'Errico, Meneganzin and Colage 2026 or Sterelny's work on epistemic
niches; they are named in the brief and cited from it. No number in the model comes from any of these.

## Post hoc

- The plateau measure and the plateau s*. **[PH]**
- The fine grid (s = 0.32, 0.34, 0.36, 0.38 at m = 2, 3, 3.3, 60 worlds each) was added after the main run to sharpen s*. **[PH]**
- The run-up reading of K_kept and the time to reach level 6. **[PH]**
- The W / (1 + f) equivalence. **[PH]**
