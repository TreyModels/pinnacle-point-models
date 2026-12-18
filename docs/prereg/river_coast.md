# River vs Coast pre-registration

Written 18 December 2026, before any outcome run. Code: `models/river_coast/rc.py` (model), `test_rc.py` (4 tests),
`mc_rc.py` (driver, resumable), `analyze_rc.py` (analysis, written before outcomes are read).
Parents: `results/RESULTS_e3.md`, `e3b`, `e3c` (teaching alone holds about 4 hidden steps, marks raise the ceiling),
`results/RESULTS_festival_toy.md` (gatherings), `results/RESULTS_p19.md` (contact keeps knowledge).

## Question

The Nile Middle Stone Age (Nubian Levallois) looks stable and conservative. The South African south coast looks
inventive and unstable (methods appear, vanish and return). Can contact structure alone produce these two regimes?

**Caveat to carry into every write-up.** The archaeological contrast is partly an effort and preservation artifact.
The Nile valley has had far less targeted work than the south coast caves, and North African beads at Bizmoune,
Morocco, about 140 ka, are among the oldest anywhere. The model asks only whether contact structure can make the
two patterns. It cannot say the patterns are real.

## Model (all typed in, all [A]; model years are not calibrated)

E3c's people and rules (V = 5 settings a step, A = 12 attempts a year, cost 0.1 days a step x (1 + f), f = 1, giving up
after W = 5 years of payoff, teaching boost m for up to 3 learners per holder, payoff 20 x (1 + 0.2 (L - 1)) days,
marks per band with p_make 0.5, cost 2, decay 0.05) on 10 bands of 10 people (100 people in both regimes, same
everything else). A person holds a level L (a chain of L steps, max 10). A learner aims at the top level held in the
band's pool this year. A band's pool is the band plus the bands it meets this year. The teaching boost works inside
the pool. A holder of the pool's top level finds the next step with chance r x inv a year (r = 0.0005, E3c's low
setting, see below), and pays 0.2 x inv days a year while holding it ("invest in innovation").
A method is a lineage tag. An innovator makes a new tag. A learner copies the tag of the top holder in the best band
of its pool. Tags are not checked when teaching (teachers of any tag with the level can teach).

Regimes differ only in who meets whom:

- **River**: bands on a line. Each neighbour edge is active in a year with chance c_riv.
- **Coast**: each pair of bands meets with a small chance (c_low = expected pair meetings a band has a year).
  Poisson(g_freq) gatherings a year, each pulls G random bands into one shared pool.
- **Isolation shock** (both): each year with chance shock_rate all contact is cut for 20 years.
- **Food** is equal by construction. The flood pulse (river) and the reef windfall net of walking (coast) both
  are booked as the same expected windfall, 2 days a person a year. Food never changes learning. So the only difference
  is contact. The flood pulse "earned, not typed in" is NOT modelled: contact rates are parameters. [A]
- **Recovery shock**: at year 1000, 80% of people are removed in every band. Slots refill as novices at 10% a year.
  Runs last 1,500 years.

## Design

m in {1, 2, 3.3} x marks strength s in {0, 0.4} x invest inv in {1, 3} x shock_rate in {0, 0.01, 0.03} x 30 seeds.
River: c_riv in {0.1, 0.4, 0.9} (9 river cells per m, s, inv). Coast: c_low in {0.05, 0.3} x g_freq in {0.1, 0.5, 2} x
G in {3, 10} (36 coast cells). Total 540 cells, 16,200 worlds. Seeds are shared between regimes.

## Outcomes (years 300 to 1000, before the recovery shock, unless stated)

1. **Longest chain kept** (K_kept): largest level held by at least half of all people for 100 years in a row (E3c).
   **Peak**: highest level anyone holds at any time.
2. **Flicker**: SD of the highest level anyone holds (SD_top) and of the half-held level (SD_half); drops = number of
   years the top level falls, per 1,000 years.
3. **Methods**: a method is live in a year if at least 3 people hold it at level 2 or more. Turnover = methods that ever
   went live, per 1,000 years. Stasis = median life of a live method (years). Mean number live.
4. **Recovery**: years after the crash until the 10-year mean half-held level is back to 90% of the level in years 901 to 1000
   (undefined if that level is below 1; never = censored at 500). **Total loss**: highest level anyone holds falls
   below 2 after it had reached 4 (before the crash, and separately after it).

## Comparisons and verdicts (descriptive; effect sizes with 95% bootstrap intervals first)

- Primary contrast: coast minus river on each outcome, paired by seed, m, s, inv and shock rate, pooled over the regime's
  contact settings. Then the same contrast split by contact setting (best river against each coast cell).
- Directional predictions, stated before running (either may fail): coast has higher peak and higher flicker and
  higher turnover and shorter method life than river; river has lower flicker and longer method life. Isolation shocks
  matter more to coast than to river.
- "Matches the Nile": low flicker, low turnover, long method life. "Matches the coast": higher peak, higher flicker,
  higher turnover. No pass/fail threshold; all lines are descriptive. Near-misses (point estimate on one side of 0
  with an interval across) are listed.
- Sweeps reported: contact rate (c_riv), gathering size and frequency, shock rate, and teaching boost m.

## Pilot runs before this file

Unit tests, and 6-seed pilots of 1,500 years in each regime (m = 2, s = 0 and 0.4, r = 0.002, 0.0005, 0.0002). With r = 0.002
the top level reached 10 in every world while almost nobody held more than level 1, because learners chase a top held by
one innovator. I chose r = 0.0005 (the lower E3c sensitivity value) for that reason. I looked at the pilot regime
differences (small) and changed nothing else.

## AMENDMENT 1 (18 December 2026): the Nile is now the main model. Written before any outcome of any run was read.

Trey asked for the river side to be a proper Nile model, with the coast as the comparison. At this point the generic
run (the design above, 16,200 worlds, "run 1") had been started but its outputs had not been opened. Run 1 is kept
and reported as **the generic line (no flood series)**, a control. The Nile model is run 2 and is the main deliverable.
Anything not listed here is post hoc.

Added (code: `rc.py` new options, all off by default so run 1 reproduces; `timing.py`; `mc_nile.py`; `analyze_nile.py`):

1. **Flood clock.** Each year a basin-wide flood height H (lognormal, mean 1, SD of log = flood_sd, lag-1 persistence 0.3),
   plus local noise per band (share of variance common = 0.9). flood_sd in {0.30, 0.50} (0.15 gave almost no bad floods at the 0.5 line in a pilot). These are stand-ins:
   the Roda nilometer (AD 622 onward) is the classic long record, but I did not read it, and a web search for its
   coefficient of variation and autocorrelation returned only spectral papers (De Putter et al. 1998, GRL; abstract level).
   The Roda record is a stand-in for Pleistocene variability. It is not a measurement of it. [A]
2. **Earned windfall.** Fish supply = H^1.5 (more flooded margin, more catfish spawning area), tuber supply = H^0.3
   (steadier). Food = 0.6 fish x timing efficiency + 0.4 tuber, each scaled to mean 1. Support: Wadi Kubbaniya
   (Late Palaeolithic, about 20 to 12 ka, not Middle Stone Age) shows catfish (Clarias, about 90% of fish bone in one summary) taken at
   the floodplain edge as the flood rises, and charred nut-grass (Cyperus rotundus) tubers eaten in the dry months
   (search-result summaries only, not read in full; stranding in drying pools was NOT confirmed by what I read).
   The mapping from flood height to yield is typed in. [A]
3. **Bad floods are the shocks.** If a band's food falls below 0.5 of normal (first tried 0.8 in a 6-seed pilot: bad floods in 26% of years even with the best cue, too many to be shocks), each person dies that year with chance
   0.6 x (shortfall share). "Nowhere to go": no migration. Dead slots refill as novices at 10% a year. [A]
4. **Contact earned from the flood.** Neighbour contact chance = c_riv x (1 + c_pulse x (food of the two bands - 1)), with
   c_pulse in {0, 1}. Good floods mean shared pools and more meetings. [A]
5. **Timing cue** (`timing.py`, then fed into the chain model as an efficiency and a cost): river (see the water rise,
   error SD 2 days), Sirius rising (calendar, so it inherits the flood's onset jitter of 10 days), moon counting (same
   jitter plus counting drift 3 days), none. Window half-width 7 days. At the coast the spring-tide cue is compared:
   local tide watching (1 day notice, 2 day walk) against moon counting. All numbers typed in. [A]
6. **Coast comparison with the same flood noise** ("coast_var"): same flood_sd, but bands' noise is independent (common share 0.1),
   so bad years are local, not basin-wide. Run 1's coast (no flood noise) stays as the pure contact comparison.
7. Run 2 design: Nile arm: m {1, 2, 3.3} x s {0, 0.4} x inv {1, 3} x c_riv {0.1, 0.4, 0.9} x cue {river, star, moon, none} x
   flood_sd {0.30, 0.50} x c_pulse {0, 1}, 20 seeds. Coast_var arm: m, s, inv as above x c_low {0.05, 0.3} x g_freq {0.1, 0.5, 2} x
   G {3, 10} x flood_sd {0.30, 0.50}, moon cue, no isolation shocks, 20 seeds. Same outcomes as above plus the share of years
   with a bad flood and mean population. Same 80% crash at year 1000.
8. Question 5 (extra, directional prediction stated now): counting (moon or star) does not pay at the Nile, because the river
   itself is a better, free cue; it does pay at the spring-tide coast because the walk needs lead time.

## AMENDMENT 2 (18 December 2026): run 3, learner rules, a drying what-if and a stasis arm. DESCRIPTIVE. Written before any run 3 outcome.

Context: Rose and others 2026 (Science, DOI 10.1126/science.aeg9511), read only as a news summary: Nubian groups in Dhofar
at about 109 to 95 ka. Around 95 ka the rains failed, springs dried one by one, groups retreated to water refuges and were
cut off from newcomers. The Nubian method then vanished and the Mudayyan replaced it with no intermediate form across 272 sites.
Stringer's alternative (as reported): small survivor groups were absorbed into later waves at levels genetics cannot detect.
Huw Groucutt's public criticisms of Rose and others (as relayed to me, not read): the Nubian Levallois pieces may not belong with the OSL dates
(most are surface finds); Nubian Levallois could be an independent local invention (convergence); Nubian technology recurs across many regions over hundreds of
thousands of years. Step 3 below tests the last two in the model. **The drying scenario is a what-if test of rigid against predictive ways of life
under drying. It is not a model of the known Oman event.** Runs 1 and 2 found that more mixing hurt and isolation helped, probably because learners
chase the top level in their pool. Thresholds here are descriptive. Effect sizes and near-misses are reported. 20 seeds a cell.
Code: new options in `rc.py`, all off by default (runs 1 and 2 reproduce), driver `mc_run3.py`, analysis `analyze_run3.py`.

**Step 1: learner rules.** Rule `top` (runs 1 and 2). Rule `prestige`: a learner who needs a target draws a teacher level from the pool,
with chance proportional to (people at that level in the pool) x exp(0.5 x level), and aims at that level if it is above its own.
Rule `gap`: aim at the pool top as before, but the teaching boost falls with the distance to learn, m_eff = 1 + (m - 1) x 0.6^(gap - 1),
gap = target minus own level. [A] Lean design: rule {top, prestige, gap} x m {2, 3.3} x s {0, 0.4}, inv 1, flood SD 0.3, Nile (river cue)
at c_riv 0.1 and 0.9, coast (flood noise, moon cue) at low mixing (c_low 0.05, 0.1 gatherings a year, 3 bands) and high mixing
(c_low 0.3, 2 gatherings a year, 10 bands), and Nile and coast each with isolation shocks 0.03 a year. 1,440 worlds. 1,500 years, no crash.
Questions: (i) fidelity, Nile above coast in level held; (ii) flicker, coast below Nile in SD of the top level; (iii) mixing hurts, high
mixing below low mixing in level held. Report which rule turns each around. The rule used in step 2 is chosen after seeing these results:
the one where Nile against coast and the mixing effect are least extreme, and I will say why. That choice is post hoc by nature. [PH]

**Step 2: Oman-style drying what-if.** Aridity a rises linearly from 0 at year 400 to 1 at year 400 + D (D = 300 or 1,000), then stays. Runs last D + 900 years, no crash.
With a: the share of patches abandoned rises to dry_loss, bands in abandoned patches are removed and not refilled (people
retreat to refuges, extra people are not modelled); contact chances fall by (1 - 0.9a); mean food falls by (1 - dry_food x a);
flood variance rises by (1 + a); the famine rule (food below half of normal kills) is as in run 2. Moderate (dry_loss 0.5, food 0.3) and
severe (0.8, 0.5), plus a no-drying control. [A] Ways of life: **rigid-faithful**: river contact (c_riv 0.4), free river cue (efficiency
0.96, cost 0.3), no marks, teaching boost 3.3, innovation x0.25. **Predictive**: coast contact (c_low 0.05, 0.5 gatherings, 5 bands), moon counting cue
(efficiency 0.89, cost 0.5), marks s = 0.4, teaching boost 2, innovation x1. Cross arms: rigid-faithful on coast contact and predictive on river contact
(to separate contact from way of life). Outcomes: P(population survives to the end); P(the old method survives), where a method is live
with 3 or more holders at level 2 or more, taken in the year before drying and again at the end; years from the drying start until
the old method falls below 3 holders; longest chain kept in the last 300 years; P(a new lineage replaces the old one): population survives, old
method gone, a new method live. That is the Mudayyan-like break (no intermediate form is modelled, so "break" only means "different lineage").
**Stringer arm (cheap):** after drying, at year 400 + D + 200, a new wave of people at level 4 with a new lineage tag refills the abandoned
patches. 200 years later I report the share of level-2-or-more holders on the old lineage and the old lineage's top level against its top level at arrival. [A]

**Step 3: stasis, with convergence.** 6,000 years, no crash, everyone starts holding level 4 with lineage 0, style N (the "Nubian-like" style). Arms: opaque or
transparent (ladder: learners climb one step at a time); innovation x1, x0.1, x0.02; Nile (river cue, c_riv 0.4, flood SD 0.3) and coast_var (low mixing); m = 2, s = 0.
Convergence: each band-year, with chance 0.0005 (independent invention rate) one random person invents a level-4 method from nothing as a new lineage, style N with a
style-attractor probability p_attr in {0.1, 0.5, 0.9}, otherwise another style. Innovation steps (level up) make a new lineage inheriting its parent's style with chance 1 - 0.1 and
a random style otherwise [A]. Outcomes: P(level 4 still held by half of people at the end), first year it falls below half, years style N is live (3 or more holders at level 2 or more); of those years, the
share where the original lineage 0 is live (unbroken) and the share carried only by lineages that began later (repeated reinvention).
**Surface sampling (cheap, does not reuse `dig()`, which is built for coastal sea-level histories):** from each world's style-N person-years, draw 60 pieces. 10% are buried and dated to
their year (8 pieces at most); 90% are surface finds with no usable date. Report whether the buried dates (largest gap, coverage) separate worlds that are
mostly unbroken (share at least 0.8) from worlds that are mostly reinvention (share below 0.5), as an area under the ROC curve with a bootstrap interval, and whether the style
appears in the surface sample at all. [A]

**Load rule.** Up to 6 workers when the 1-minute load is below 40, else 3. Cuts to the grid for load are recorded here as amendments.

## AMENDMENT 3 (18 December 2026): read after step 1 and step 2 outcomes. [PH]

- Step 1 outcomes were read before step 2 and 3 ran. I chose `prestige` for steps 2 and 3 (Nile against coast and mixing effects least extreme there; the pool-top chase is gone). That choice was the one pre-registered as post hoc.
- Step 2 as pre-registered gave almost no worlds in which the old lineage still existed when the wave arrived (200 years after the drying ends). So I added the Stringer arm with the wave arriving **at the end of the drying ramp** (D after the start), 320 worlds. This is post hoc. The pre-registered timing is also reported.
- In step 2 the control world (no drying) already loses the old lineage in most rigid worlds (lineages turn over), so "old method survives" is reported with the control beside it.
- Step 3 measurement fix (post hoc, before re-reading step 3 conclusions): in the first step 3 run, "unbroken" meant lineage tag 0 only, so descendants of the original (new tags made by an innovation step) were counted as "reinvented". Wrong. Now every lineage carries a root: descendants keep their parent's root, an independent invention or a new wave makes a new root. Unbroken = style N carried by something descended from the original root. Reinvented = style N carried only by independent roots. The step 3 grid was rerun with this fix. The first run is discarded.
