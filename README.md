# Pinnacle Point models: coast, tide calendars, prophets and cumulative culture

[The Ecology of Cumulative Technological Knowledge — paper, code and replication guide](publication/theory/README.md)

Agent-based models asking what could have sparked, and repeatedly lost, "behavioural modernity" on the south coast of
South Africa (Pinnacle Point / Mossel Bay, from about 164,000 years ago). By Trey Menefee, built with AI assistance.

This repository is the full audit trail: every model version, the ones that failed, the raw results, the assumptions,
and the literature notes behind the parameters. Rule throughout: mechanisms go in, outcomes must come out. Nothing that
we report as a finding was written into the model as a starting advantage.

Public page (one scrolling story, built from the result files): https://treymodels.github.io/pinnacle-point-models/
Source in `site/`; data rebuilt by `scripts/build_data.py`.

## Two hypotheses and what the models say

**A. A coastal windfall paid for it.**
- Shellfish alone are not enough. At the measured average Cape return (1,492 kcal/h, De Vynck et al. 2016, about 1.5x
  inland plant gathering), using the shore adds about nothing compared with bands that only hunt, scavenge and gather
  inland. At the measured best case (about 3x, men, best conditions) it adds about one person per band, and only with
  a tide calendar (P14).
- Simple nets (rope and stones, invisible archaeologically) are the one coastal food that gives large gains: at 1.5-2x
  inland returns, coastal bands grow 35-66% and gain 0.7-1.3 skill levels (P5). The one measured cast-net rate we found
  (modern gear, a lake) is about 1x, where nets do nothing. This is the key unmeasured number.

**B. How knowledge accumulates: Henrich (more heads) or Hidalgo (knowledge split across people)? Both.**
- Nets raise skill through headcount; each person knows slightly less (Henrich).
- The tide calendar is a ladder of pieces held by different people (moon-day count, daily shift, seasonal shift,
  which lows go deep); some pieces need others first (Hidalgo, zone of proximal development).

**Layers that had to be added, each a discovery**
1. Prophet: whoever can say "the low shore opens in sixteen days" is checked by events and gains standing (P7).
2. Lore: bands remembering that the tide is predictable makes rediscovery 2-5x more frequent (P8).
3. Office or trap: secrecy plus mild deference gives a lasting, competent office; strong deference gives power
   without knowledge (P9).
4. Teaching fidelity is the master variable across 3,000 random worlds (P10).
5. Adolescence: with knowledge as a ladder, about 10 years of youth learning is the threshold, and it nearly pays for
   itself; a shared surplus (cooperative nest) is the predicted missing piece (P11, P12).
6. Residence: whether bands lived on the shore, visited, or moved camp with spring tides depends on an unmeasured
   cost of coastal camping; with a calendar, spring-tide camp moves (Marean's prediction) emerge at ~10% (P13).
7. Climate shocks: the coast is a partial refuge (a fifth to a quarter fewer band die-outs); shocks test whether
   knowledge survives, they do not create it (P15).

## Wrong turns (kept on purpose)
- First rev9-derived model gave ritual its advantage through starting parameters ("baked in"). Rebuilt on tide physics.
- Learners drew beliefs per cell instead of per belief; tie-breaks favoured new-moon days; skill slots made learning
  zero-sum; the bow's coin flip counted as loss. All fixed (see results files).
- A free 60% coastal windfall was about 7x the best real case. Replaced with food earned from real tides (P3).
- The tide calendar's calorie value at real Mossel Bay tides is small (P1, P2): about 2% of food at 1.5x.
- Stone tidal fish traps were first treated as possibly ~5,000 years old; the source concludes a pre-colonial age
  cannot be entertained.
- For a while the 1,492 kcal/h baseline was wrongly attributed to Torres Strait data; it is De Vynck et al. 2016.
  Runs at 4.5x (P6-P13) are above any measured return; 3x is the measured best case.
- Teaching ended when the learning window closed, so adults stopped learning. Fixed with lifelong learning inside the
  zone of proximal development (P12).
- "People visited the coast rather than settled" was a setting, not a result, until P13 modelled camp choice.

## Layout
- `models/tide_abm/` tide physics (harmonic constants for Mossel Bay), early calendar and economy models, tech-tree
  models (tree.py to tree6.py) and their Monte Carlo drivers.
- `models/provisioning/` daily go-or-stay foraging model on real tides (prov.py), learnability (learn.py), fishing,
  traps and cast nets.
- `models/prophet/` prophet, lore, office, teaching window, ZPD, residence and shock models (prophet.py plus every
  earlier version prophet_v1..v6), drivers mc_*.py, and the daily food tables they read.
- `results/` RESULTS_*.md for every revision (b2-b5, econ, tideMC, p3-p15), raw JSON/JSONL, and
  ASSUMPTIONS_for_review.md (story claims, parameters marked measured/hypothesised/assumed, known flaws).
- `research/` literature notes behind the parameters (beach menu, residence, climate shocks).
- `earlier/` the predecessor models (domus-toy, domus-tide including flawed runs, JavaScript rev7-rev9).

## Revision index
| rev | question | file |
|---|---|---|
| T1-T2b | can a tide map be found, held, lost; does ritual help? | results/RESULTS_tideMC.md |
| econ | carcasses vs scheduled hunting vs shellfish | results/RESULTS_econ.md |
| B2-B5 | tech tree: copying loss, capacity, windfall, bow, teaching window | results/RESULTS_b2..b5.md |
| P1-P2 | calendar value and learnability on real tides | models/provisioning/ |
| P3 | earned food instead of free windfall | results (in ASSUMPTIONS / index) |
| P4 | spears, traps, cast nets | results/RESULTS_p4.md |
| P5 | cast nets in the band model | results/RESULTS_p5.md |
| P6 | shellfish return swept 1.5-4.5x | results/RESULTS_p6.md |
| P7-P9 | prophet, secret rite, lore, deference | results/RESULTS_p7..p9.md |
| P10 | 3,000-world Monte Carlo of all assumptions | results/RESULTS_p10.md |
| P11-P12 | teaching window; lifelong ZPD learning | results/RESULTS_p11.md, p12 |
| P13 | residence choice | results/RESULTS_p13.md |
| P14 | coast vs inland-only | results/RESULTS_p14.md |
| P15 | climate shocks | results/RESULTS_p15.md |

## Running
Python 3 with numpy. Tide and provisioning models run in seconds; Monte Carlo drivers take `SEEDS WORKERS`
arguments, e.g. `python3 mc_shock.py 8 4`. Prophet-model drivers need `daily_gain.json` and `daily_res.json` in the
working directory (exported from models/provisioning/prov.py).

## Main open numbers
Average (not peak) Cape shellfish return by tide height; fibre cast-net catch rates; the inland cost of camping on the
shore; size of inland food loss in Pleistocene stadials. Learning, deference and lore rates are assumptions; P10 shows
which ones matter.

## Notes on this public copy
- Private machine and server paths were replaced throughout the history before publishing (`/Users/<name>/` -> `~/`,
  server work directories -> `./server/`, a sandbox output path -> the working directory). Inside
  `earlier/domus-rev7-server/results/domus-rev7-results.tgz` this changed one line of `run_rev7.log`, so that file's
  entry in both copies of `SHA256SUMS` was updated. No model code or result values changed.
- `results/p10_mc.json` in the first commit held only 6 of the 3,000 P10 draws (a partial checkpoint). It was
  regenerated with the same seeds (`models/prophet/mc_prophet.py 3000 4`). The regenerated `RESULTS_p10.md` is
  byte-identical to the committed one, so the full file matches the published summary.
- `models/prophet/prophet.py` `run()` gained an optional `log` argument (a per-year, per-band record); with `log=None`
  results are identical to before (checked on four configurations).

