# Rev P18: can sampling alone make flickers?

12 Dec 2026. Branch `p18-dig-bias`. Pre-registration: `docs/prereg/p18_dig_bias.md` (committed before any run).
Code: `models/dig/dig.py` (the reusable `dig(history, params, rng)`), `run_p18.py`, `robust_p18.py`, tests in
`test_dig.py`. Raw numbers: `results/p18_mc.json`, `results/p18_robust.json`. Tables: `python3 models/dig/tables_p18.py`.

## Verdict against the pre-set rule

**Fail. Flickers cannot be inferred from presence or absence at current effort.**

At mid-range digging effort (17 sites, about 14 layers per site, about 0.32 m³ dug per layer), with every other sampling
setting drawn from its range, a trait that was really there the whole time shows **two or more apparent region-wide gaps
of 5,000 years or more** in:

- **70 percent** of records when the trait was continuous everywhere (history a);
- **84 percent** of records when it was always known but used at a moving share of sites (history b).

The rule said fail if either is over 20 percent. Both are far over. The all-mid baseline gives the same answer (71 and
94 percent). So do the two stricter gap definitions: 60 and 78 percent even when a gap must contain at least 3 empty
layers from at least 2 different sites.

Worse for the flicker premise: records from **real** flickers (history c) look the same. They show two or more gaps in
83 percent of cases, the same as patchy use (84 percent). The count of gaps carries almost no information about whether
the trait was really lost.

## What the record looks like

| true history | 2+ gaps (primary) | 1+ gap | 2+ gaps, no empty layer needed | 2+ gaps, 3+ empty layers from 2+ sites | mean apparent gaps | positive layers (of about 206) |
|---|---|---|---|---|---|---|
| (a) continuous | 70% | 89% | 74% | 60% | 3.0 | 84 |
| (b) patchy, never lost | 84% | 94% | 85% | 78% | 3.8 | 53 |
| (c) true flickers | 83% | 94% | 85% | 77% | 3.8 | 56 |
| (d) late onset (60 to 80 ka) | 61% | 86% | 62% | 57% | 2.1 | 25 |

Why so many gaps? About 50 to 80 positive layers spread over roughly 100,000 years is one every 1,500 years or so. They
come in clumps, because sites are empty for long spells and coastal caves are cut off when the sea is low. Random scatter
alone then leaves several 5,000-year holes. Dating error widens them.

More true losses do not make more apparent gaps. Records with 1 true gap show 2+ apparent gaps 80 percent of the time.
Records with 4 true gaps show 84 percent. Gap length (2 to 15 kyr) makes little difference either (82 to 85 percent).

## The four dates: how biased each one is

Bias = observed minus true, in thousands of years. Negative means the record makes it look too young. Median, then 10th
and 90th percentiles, then the share of records where the date can be computed at all. Mid effort, other settings drawn.

| true history | possible | first seen | last gap | common |
|---|---|---|---|---|
| (a) continuous | +13 [-1, +32]; 99% | +7 [-12, +24]; 100% | -58 [-99, +7]; 100% | -65 [-100, -5]; 54% |
| (b) patchy | +13 [-3, +36]; 98% | +4 [-21, +21]; 99% | -74 [-102, -9]; 99% | -70 [-100, -15]; 29% |
| (c) true flickers | +14 [-4, +36]; 98% | +4 [-20, +22]; 99% | -10 [-59, +50]; 99% | -20 [-75, +5]; 41% |
| (d) late onset | +29 [+9, +83]; 96% | +17 [-2, +60]; 98% | -7 [-28, +9]; 98% | -10 [-30, 0]; 53% |

Plain reading:

- **First seen** is not too young on average. It is too old, by about 4 to 17 kyr. The classic Signor-Lipps effect
  (first find later than true onset) is real but is outweighed here: the oldest of many noisy dates tends to be one that
  was dated too old, and a layer that straddles the onset carries an older mean age. The spread is wide (about ±20 kyr).
  For the late onset (d), the record puts the start 17 kyr too early in the median case.
- **Possible** (first seen plus a 95 percent range extension) overshoots by 13 to 29 kyr. Under these errors, the usual
  statistical correction pushes the wrong way.
- **Last gap** (end of the last time it is missing everywhere) is the worst date. For a trait that was never lost, the
  record puts the last loss about 58 to 74 kyr after onset. Take-off looks far later than it was. For true flickers the
  median bias is small (-10) but the spread runs from -59 to +50.
- **Common** (present in most well-dug sites) often cannot be computed (29 to 54 percent of records give a date). When it
  can, it is late by 10 to 70 kyr.

## How much digging would it take?

Two different goals.

**Goal 1: make continuous histories rarely show 2+ gaps (under 5 percent).** No cell in the pre-registered grid reaches
this. At 80 sites and 16 times the mid volume (about 5 m³ per layer), with 14 layers per site, it is still 11 percent (a)
and 16 percent (b). It takes 80 sites, about 5 m³ per layer **and** about 100 layers per site to get to 2 and 3 percent.
More layers per site (finer time slices) matter most:

| layers per site (mid effort otherwise) | 2+ gaps (a) | (b) | (c) |
|---|---|---|---|
| 5 | 87% | 85% | 85% |
| 14 | 68% | 84% | 84% |
| 40 | 33% | 53% | 55% |
| 100 | 17% | 35% | 36% |

But at the efforts where continuous histories stop showing gaps, **true flickers stop showing them too** (2 to 6 percent
at the extreme cells). With many finds, a few layers that straddle a true gap, plus dating scatter, drop positives inside
it and break it up. The gap count never separates real from sampling flickers. Digging more just moves both together.

**Goal 2: call (a or b) versus (c) correctly 80 percent of the time.** Never reached. I used a logistic classifier on 15
features of the record: gap counts and lengths, share of empty layers, present-absent-present flips within sites,
synchronous absence across sites, and an "absence evidence" score built from the find density. A version with pairwise
interactions did about the same.

| sites | volume x mid (0.32 m³) | correct calls | continuous called right: (a) / (b) | flickers called right |
|---|---|---|---|---|
| 5 | 1 | 57% | 68% / 40% | 59% |
| 17 | 1 (mid effort) | 57% (58% with interactions) | 67% / 36% | 63% |
| 17 | 16 | 62% (63%) | 85% / 25% | 69% |
| 30 | 4 | 60% (61%) | 82% / 37% | 61% |
| 80 | 16 | 61% (63%) | 89% / 29% | 64% |
| 80 | 16, 100 layers, 2% dating error | 66% (67%) | | |
| 80 | 16, 400 layers, 2% dating error | 66% (67%) | | |

The best I found was 67 to 68 percent. The confusion is almost all between **patchy use (b) and true loss (c)**. At high
volume, a trait used everywhere (a) is correctly called continuous 85 to 89 percent of the time, but true
flickers are still called right only about 64 percent of the time. A trait known all along but used at
only some sites at a time looks like loss and return, at every effort tried. Better dating alone (1 to 2 percent error at
mid effort) did not help: 58 to 61 percent.

So the honest answer to "how much more digging" is: **for presence or absence data of this kind, no feasible amount**.
Telling patchy use from real loss needs a different kind of evidence. Examples: whether the know-how itself persists in
other forms (production debris, related techniques), or a direct test of synchrony across many sites dated to within a
few thousand years.

## Sensitivity: what the verdict hangs on

**One parameter at a time** (others at mid). P2 for (a) stays above 20 percent at both ends of every range, except
**layers per site** at 40 (10 percent). P2 for (b) never falls below 44 percent for any single parameter. Settings that
barely matter: sea-level threshold, low-sea occupancy, washout, drowned share, coastal share, occupation spell length,
systematic dating error, spread of volume and density. They change P2 by a few points.

| parameter | P2 (a) / (b) at low end | at high end |
|---|---|---|
| layers per site (5 to 40) | 100% / 99% | 10% / 44% |
| artefact density (0.5 to 50 per m³) | 100% / 83% | 23% / 52% |
| volume per layer (0.05 to 2 m³) | 100% / 94% | 32% / 58% |
| sites (5 to 30) | 100% / 97% | 34% / 70% |
| pieces needed to recognise (1 to 3) | 46% / 80% | 88% / 98% |
| dating error (5 to 20%) | 61% / 90% | 86% / 96% |
| share of layers directly dated (0.2 to 1) | 93% / 99% | 69% / 94% |
| preservation e-folding (50 to 1000 kyr) | 93% / 98% | 67% / 93% |

**Global pass** (all 19 sampling settings drawn at once, 20,000 records per history). Overall P2: 61 percent (a), 73
percent (b). First-order shares of variance: artefact density 0.07, layers per site 0.06, volume 0.04, sites 0.01,
everything else under 0.01 (for (b) all are 0.03 or less). Most of the variance is in the random history and dig itself,
not in any one setting.

**The parameter the verdict hangs on is the number of layers per site** (time resolution), together with the expected
finds per layer (density times volume). If typical southern Cape sites have about 100 dated layers, not 14, P2 for (a)
drops to about 17 percent, below the fail line. (b) still fails at 35 percent. So the fail is carried by the patchy-use
history. It survives every single-parameter change tried.

**Post-hoc robustness check** (added after seeing results, logged in the prereg). Forcing a layer break at every empty
spell of 1 kyr or more changes little: P2 is 63 percent (a), 82 percent (b), 82 percent (c). Correct calls stay at 56 to
68 percent.

## What is assumed

Everything numeric. The web search found no page I could open: two fetches failed because the hosts are outside this
container's network allowlist. Search snippets (not read, not cited as evidence) mentioned about 135 occupation layers at
PP5-6 between about 110 and 50 ka, and 8 to 12 percent errors on MSA OSL ages. These suggest my layer range (5 to 40,
mid 14) may be **too low** for the best sites. That is the most important number to pin down. Other calls of mine:

- Sea level is a hand-drawn glacial-shaped curve, not data.
- Trait recognition is a Poisson count with a threshold. There are no false positives, no intrusive artefacts and no
  mixing between layers. Each of these would fill gaps, so leaving them out favours the sampling objection.
- Layers are cut at random points in each site's occupied time, so one layer can average over a long empty spell. The
  check above shows this does not drive the result.
- Undated layers are interpolated in stratigraphic order. Within-site order is always respected.
- History (b) uses a latent smooth process per site and a moving regional share between about 0.3 and 0.8 on average.
  Patchy use with a higher share would look more like (a).
- "Region" is the dug sites plus unexcavated or drowned site-groups. The truth is measured on all of them.

## What is fragile

- **Layers per site.** The fail for history (a) alone depends on it. The fail for (b) does not.
- **The 5,000-year gap threshold** set by the rule is short compared with 10 percent dating errors on 100,000-year-old
  ages (about 10,000 years at 1 sigma). A gap rule tied to dating error would be fairer to the flicker premise. It was not
  pre-registered and was not run.
- **The classifier** is simple. A stronger one might gain some points. It cannot fix (b) versus (c), because the
  information is not in presence or absence. Patchy use and real loss produce near-identical records at every effort.
- **History (b)** is one version of patchy use. If real patchiness were rarer, (a)-like behaviour would dominate and a
  very large dig could separate it from flickers.
- **No real site data** went in. This is a test of the logic of inference, not of the actual southern Cape record.

## Bottom line

Under assumed but broad sampling settings, apparent flickering is the normal look of a continuous trait in a 17-site
record. Real flickers look no different. The design review's cheap objection holds: the project's flicker target cannot
be read from presence or absence alone at current effort. The models should be scored against evidence that separates
loss of knowledge from loss of use. `dig()` is ready for any model's output to pass through before such scoring.
