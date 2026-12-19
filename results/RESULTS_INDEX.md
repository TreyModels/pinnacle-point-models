# Results so far: index (9 Dec 2026)

All model years are uncalibrated. See ASSUMPTIONS_for_review.md (in tide_abm/) for every assumption and known flaw.

## Earlier JS models (rev7 to rev10a)
- rev7: `RESULTS_rev7.md` (not in this repository; rented server, 370 runs). Exploratory.
- rev8: `domus-rev8/rev8/results/rev8/` (RESULTS_rev8.md, rev8.jsonl, PREREG_rev8.md). Most predictions not supported; markers removed dropped ties but gave no complexity gain.
- rev8b (lifetime contacts): `domus-rev8b/`. Share of lifetimes meeting >150 people: about 7% without the windfall, 33–36% with it.
- rev9: `domus-rev9-server/results/rev9/` (RESULTS_rev9.md, rev9.jsonl). Windfall did not raise complexity per person in any cell; hoarding rule leaked (keepers 81–100%).
- rev9 Monte Carlo: `RESULTS_mc9.md`, `mc9.jsonl`, `mc_draws.json` (not in this repository). 0/400 draws met the "scarce but persistent" targets.
- rev10a overlay: `rev10a_overlay.tgz` (not in this repository; run status not recorded here).
- rev9 package: `rev9_pack.tgz`.

## Python toy and tide models (domus-toy, domus-tide, tide_abm)
- `domus-toy/`: first calendar toys (cal.py, cal2.py, cal3.py, RESULTS_mc3.md). Ritual advantage there was built in (circular); superseded.
- `RESULTS_tideMC.md` (rev T2b): tide map found and lost often (median about 7 origins in 4,000 years) but rarely held by more than 1% of coastal adults; ritual as a memory aid +2 points on average.
- `RESULTS_econ.md` (rev T3): no stepping stone from scheduled hunting to the tide map; scheduled hunting itself never took hold; coastal bands more unequal but not richer.
- Tech tree runs (results printed in chat, raw json in domus-tide/tide_abm: tree_mc.json, alloc_mc.json): windfall raises the community stack about 2 notches, through more people; assigning youths to gaps roughly doubles skills held.
- `RESULTS_b2.md`: Henrich vs Hidalgo. Copying loss and band size matter most; capacity matters; linking cost not tested fairly (notches needed only 1–2 people). Nutrition adds about a third of a notch on the coast.
- `RESULTS_b3.md`: frontier with skill cap. Bow did not help spread; ate capacity (artefact of the cap).
- `RESULTS_b4.md`: no cap. Bow assembled in 73/80 worlds, carried by frontier bands about 12% of the time; still cost about half a notch; no spread gain. Band size, encoding, learning cost, link reliability drive bow persistence.
- `RESULTS_b5.md` (B5b, fixed): removing windfall −2.1 coastal notches, long window −1.0, graduation gate −1.0 (inland −1.1); markers' strength no effect; bands converged on adulthood at about 20–21; child death up to half of births harmless; bow still lowers the stack (traced to the +3% home benefit assumption). Spread into empty land failed in every version.
- `RESULTS_p17.md` (P17, question outlives answer): stories carrying only a sign-result pair. Pre-registered verdicts: Test A serious fail (Own stories relight 2x slower than no stories; shore stories die in breaks of 50+ years and lore about live problems crowds attention); Test B fail (no self-feeding). Prereg in docs/prereg/.

## Sampling test (P18, 12 Dec 2026, branch p18-dig-bias)
- `RESULTS_p18.md`: can archaeological sampling alone make flickers? **Fail for the flicker premise.** At mid digging effort (17 sites), a continuous trait shows 2+ apparent gaps of 5+ kyr in 70% of records, patchy-but-never-lost use in 84%, real flickers in 83%. No effort tried gives 80% correct calls (best about 67%); patchy use and real loss look the same. Verdict hangs most on layers per site. Reusable `dig()` in `models/dig/`. Prereg: `docs/prereg/p18_dig_bias.md`.

## River vs coast / Nile model (18 Dec 2026, branch river-coast)
- `RESULTS_river_coast.md`: can contact structure alone make a stable Nile and a flickering coast? **No stasis anywhere** (methods turn over every 40 to 60 model years). Nile beats coast on fidelity (level held by half 1.54 vs 0.69; method life 84 vs 61 y; crash recovery 76 vs 126 y). **Flicker prediction failed**: the coast flickers less (SD 0.47 vs 0.59). Coast peak higher by 0.3 of 10. Counting loses to the free river-rise cue on the Nile and pays at the spring-tide coast (typed-in cue errors). Prereg plus Amendment 1: `docs/prereg/river_coast.md`.
- `RESULTS_river_coast_run3.md` (run 3): learner-rule check (top-chase, prestige, gap); Oman drying what-if; stasis and convergence arm. Nile fidelity edge survives all rules but shrinks under prestige; "coast flickers less" mostly vanishes; mixing hurts the coast under every rule. Drying: old method lost everywhere; rigid-faithful keeps a little more; survival driven by how shared bad years are. Transparent methods ratchet rather than freeze; buried samples cannot tell lineage from reinvention (AUC 0.49, few reinvented worlds). Amendments 2 and 3 in the prereg.

## Place capture (19 Dec 2026, branch explore/place-capture)
- [RESULTS_place_capture.md](RESULTS_place_capture.md): 640 paired worlds testing site-attached traces under repeated movement at equal food, teaching and population. At standard trace parameters the 12-site annual cycle loses 2.01 late levels, while ten-year stays almost restore the fixed-site result. Slow remaking leaves substantial loss even with long stays. Portable and no-trace controls reproduce exactly. Pre-reg: `docs/prereg/place_capture.md`.
