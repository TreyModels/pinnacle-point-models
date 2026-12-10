# What changed in revision 5

Every change is a switch that is **off by default**. With all switches off, the model reproduces revision 4 exactly. `node rev5/fingerprint.js` checks this against an untouched copy of the rev4 model (`rev5/rev4_model_original.js`). All new random draws use a second random stream, so the rev4 draws are never disturbed.

## New model settings (`src/model.js`, `DEFAULTS`)

| Setting | Default | What it does |
|---|---|---|
| `maxP` | 24000 | Capacity for practices created in one run (the rev5 tests use 60,000). |
| `world` | 0 | `1` = grid world: `gridW × gridH` band slots (10 × 10), row 0 is the coast. Short ties link each slot to its 4 neighbours, plus `nLong` long ties per band drawn with probability ∝ exp(−distance / `tieDecay`). No fixed refugia. Empty slots can be refounded by fission or dispersal. |
| `initPerBand` | 16 | Agents per band at the start. |
| `firstBirthLink` | 0 | `1` = a woman can't give birth before `max(15, w + fbGap)`, where `w` is her dependency window. A longer childhood now costs reproduction. |
| `hazChild` | 1 | Multiplier on background mortality before age 15 (demographic calibration only). |
| `dispersal` | 0 | After 5 straight years with a food ratio below 0.8, this share of a band moves to its best-fed partner band, or to an empty neighbouring slot if no partner is well fed. |
| `redisc` | 0 | Rediscovery (see below). |
| `pdRho`, `pdK` | 0.5, 0.5 | Rediscovery: correlation between discovery difficulty and learning cost; reinvention rate. |
| `herit` | 0 | `1` = dependency window `w` and exploring share `xs` are inherited from the mother with mutation (`wMut` 0.5 years, `xsMut` 0.03). |
| `fertBeta` | 0 | With `herit`: fertility is multiplied by `max(0, 1 + fertBeta × (own productivity / band mean − 1))`. |
| `regimePeriod` | 0 | If above 0, climate regimes switch on average every `regimePeriod` years. At 0, the rev4 rule applies (about every 100 years at default climate variability). |

## Scheduled band events

A schedule entry is `{ t, bands, ... }`, where `bands` is `'coast'`, `'inland'`, `'iso'`, `'mainland'`, `'all'` or a list of slot numbers.

- **`bandSet`** changes band settings:
  - `richMul`: richness becomes starting richness × value.
  - `wfLow`: low-skill windfall. It adds `(value − 1) × starting richness` of food per worker-equivalent. The skill multiplier does not touch it, and a child's forgone share counts in the cost of subsidizing that child.
  - `wfSkill`: skill-intensive windfall, which multiplies richness, so skill multiplies it too.
  - `ov`: per-band `devShare` and `coop`.
  - `iso: 1`: cuts the band off completely. No tie of any kind crosses the boundary, and no migration, fission or dispersal crosses it. This fixes the rev4 isolation leak.
- **`snapshot: 'name'`** records every practice present in those bands. Every 25 years the model then records when each one vanished from the whole region and when, if ever, it came back.
- **`originStart: true`** starts a window for measuring where complex practices are invented.

## Rediscovery

- Every practice gets a **discovery difficulty** `pd`, separate from its learning cost:
  `ln(pd/5) = pdRho · ln(cost/5) + √(1 − pdRho²) · 0.7 · z`.
- When a band loses a practice (no carriers and no usable trace), the loss is logged.
- A lost practice can come back three ways:
  - **by contact:** learned from a partner band;
  - **with a migrant;**
  - **by reinvention:** when someone who knows its parent practices explores, they recreate it with chance `min(1, pdK · 5 / pd)` instead of inventing something new. It keeps its identity, even if it had died out everywhere.

## New measurements

`metrics5()` returns:
- calibration demography: median band size, survival to 15, age at first birth, interbirth interval, completed fertility, modal adult age at death, growth;
- the same statistics for coast, inland, isolated region and mainland (skill, number of practices, summed complexity, maximum depth);
- export: the share of coast-born practices carried inland;
- origin: whether complex practices are born on the coast more than its share of person-years predicts;
- rediscovery summaries, split by thirds of learning cost and of discovery difficulty;
- region loss and return;
- mean inherited traits.

`metrics()` is unchanged.

## Revision 6 (this handoff)

Two new switches in `DEFAULTS`. Both are off/neutral at their defaults, and with them the model reproduces rev5 exactly (verified: six configurations including windfalls, isolation, rediscovery and heritability give byte-identical `metrics5()` output before and after; `smoke.js` passes).

| Setting | Default | What it does |
|---|---|---|
| `novelRegimes` | 0 | `1` = every climate regime switch creates a brand-new regime (`this.regime = ++this.regimeCount`, no extra random draw). Practices tagged with a past regime keep only 0.2 of their food value (0.5 in `pickTarget`) and never become fully useful again. At `0`, the rev5 rule applies: 3 recurring regimes, and the switch draws one extra random number. Note: `ptag` is now `Int16Array` (was `Int8Array`) because regime numbers can pass 127; with 3 regimes this changes nothing. |
| `xBand` | 1 | Multiplier on learning from other bands (source quality `q = 2`, a practice carried in a tied band but not in the learner's own). In `learn()` the learning-rate factor becomes `0.7 × xBand`; in `pickTarget()` the target-quality factor becomes `0.6 × xBand`. At `1` the numbers are identical to rev5. Low values mean learning happens mostly inside your own band; high values make the between-band network matter, which is the heart of Henrich's collective-brain account. |

`novelRegimes: 1` makes climate forcing costly: after a switch, practices tagged to older regimes are worth less, so copying outdated knowledge loses value. This is what the Test 2 validation needs. `xBand` is the explicit lever for the Test 3 comparison between Trey's account (within-band learning budget) and Henrich's (between-band network).

## Scripts (`rev5/`)

| File | Purpose |
|---|---|
| `fingerprint.js` | Regression check against rev4. |
| `smoke.js` | Checks the bookkeeping with every mechanism on. |
| `calibrate.js` | Tunes demography only. Writes `calibration.json`. |
| `timing.js` | Estimates run time. |
| `test1_windfall.js` | Test 1. |
| `test2_forcing.js` | Test 2. |
| `test3_tasmania.js` | Test 3. |
| `report.js` | Builds `RESULTS_rev5.md`. |
| `pool.js`, `worker.js` | Parallel runner across all cores. It appends one JSON line per run to `results/*.jsonl` and skips finished runs on restart. |

Predictions and verdict rules are in `PREREG_rev5.md`. How to run everything is in `RUNBOOK_LUNA.md`.

## Known limitations

- The model has no postpartum infertility, so with forager-like completed fertility its interbirth interval is longer than the observed 3.3 years.
- The background adult death schedule is rev4's and gives an earlier modal adult death age than living foragers.
- Adults have no time budget, so surplus can't buy adult leisure or teaching time.
- There is no genetic alternative to learning, so the slow-change half of the standard social-learning result can't appear.
- The browser app (`abm.html`) runs the model with rev5 switches off. The new features are used only by the scripts.

# rev6 additions

Both switches are neutral at their defaults, so rev5 runs are reproduced exactly.

| Setting | Default | What it does |
|---|---|---|
| `novelRegimes` | 0 | `1` = every climate regime switch creates a brand-new regime (`this.regime = ++this.regimeCount`, no extra random draw). Food practices tagged with a past regime keep only 0.2 of their value (0.5 in target choice) for good. At `0`, the 3 regimes recur as in rev5. `ptag` is now an `Int16Array` so regime numbers above 127 don't wrap. |
| `xBand` | 1 | Multiplier on learning from other bands (a practice carried in a tied band but not in the learner's own band, source quality `q = 2`): learning efficiency `0.7 × xBand` in `learn()`, choice weight `0.6 × xBand` in `pickTarget()`. Low values mean learning happens mostly inside your own band; high values mean the network between bands matters a lot. |

**New schedule event `isoRegion: true`** (with `bands`): records `groupStats` for exactly those slots under the key `iso` in every later `metrics5()`, whether or not the slots are isolated. This lets a control run report the same region as its paired isolated run.

**Engine.** All rev6 runs use the JavaScript model. A Rust port was built and matched the JavaScript exactly, but it is not used or shipped, to keep the run simple.
