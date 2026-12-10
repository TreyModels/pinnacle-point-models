# Revision 9 design: tide-and-season knowledge, debt, and the visible category

Written 2026-12-07. Code: `src/model.js` (rev9 switches, all default off; with them off the model reproduces rev7 and rev8 exactly, tested by `rev8regress.js`). Experiments: `rev8/exp9.js`, `rev8/mc9.js`. Preregistration: `PREREG_rev9.md` (written before any rev9 run).

## Question
At Pinnacle Point (~164 ka) shellfish are a tide- and season-gated windfall, not an all-day resource. Someone has to know when to go. If that knowledge is taught, scarce and wrapped in symbol, what follows? Who ends up holding it, for how long, does the group do better or worse, and does a visible category (paint, ornament, body marking) matter? This is a model of mechanisms, not a reconstruction. Nothing at Pinnacle Point shows rank, debt or animism.

## What has to be learned (the ladder)
Rungs are cumulative; rung k+1 needs rung k.
0. Daily low-tide timing: days; nearly everyone coastal has it (the baseline; a person here gets `tideBlind` of the windfall).
1. Lunar scheduling (the big spring lows come with the moon): a couple of months of attention to find alone; about a season beside a teacher.
2. Seasonal calendar (what is good when, how tides and weather vary across the year): at least a year, and repeat years to see variation.
3. Site and hazard knowledge (which beds, which spots, when the swell turns, what is unsafe): learned slowly, partly by loss.
Learning-time numbers are stylised estimates from reasoning about the cycles (about 29.5 days to a lunar cycle, a year for seasons), not measurements. Dials: `tideTeachY`, `tideFindP`.
Evidence used: shellfish were taken at daily and monthly spring low tides (Marean et al. 2007, Nature); foragers had to schedule trips around the best times, the cave being 2-5 km inland at ~164 ka (Science News summary of Marean); experienced foragers' returns vary with the monthly tide (De Vynck et al. 2016); seasonal scheduling at younger sites (Loftus et al.). Red tide toxins are documented mainly on the West Coast of South Africa (Pitcher), not shown for the south coast; so hazard knowledge here is generic, not red-tide specific.

## Encoding: animist, symbolic, in the body
Knowledge is carried as story, taboo and ritual, so it is taught by initiation, slowly, and opaque to people who only watch. Dials: `opacity` (0 readable by watching, 1 opaque; weakens emulation and solitary rediscovery), `codeCost` (encoding lengthens teaching). The mark (tattoo, paint) is both Tilly's categorical boundary and a store: `markers`, `initAge`, `forge`, `markDur` (cheap vs permanent), `markRecall` (marked adults can re-teach rungs when no keeper is left). Assumed, not shown at Pinnacle Point: that the code existed. Link: d'Errico et al. on body culturalization and exosomatic storage as epistemic niche construction.

## Tilly's mechanisms (Durable Inequality)
Exploitation: keepers withhold a share (`tideTake`) of dependents' windfall as a debt and return it after `debtLag` years with increment `moka` (moka-style delayed reciprocity, Strathern; status comes from giving more than was received), minus a share kept as prestige (`tideKeep`). Opportunity hoarding: teaching of rungs 2-3 to non-kin is withheld by `hoard`, enforceable only if outsiders can be told apart: by marks, or by personal knowledge up to Dunbar's limit (`dunbar`, potential network). Emulation: `emulate`, `forge`. Adaptation is not modelled. Categorical pair: marked / unmarked.

## Mobility and group size
Ethnographic camps are 30-50, communities 100-200 (Hamilton et al. 2007; Dunbar). Rev8 bands peaked near 100, too large. Experiments vary `mig`, `fission` (T11) and the Monte Carlo samples them. `lcTrack` measures lifetime co-resident contacts (distinct people met by age 45) against Dunbar's 150.

## Not modelled
Seasonal calendar year-by-year inside the annual step; real tides; storage of shellfish beyond `wfNoStore`; bows (the model has generic deep practices, not named technologies); trade; any real hierarchy beyond lineage rank.

## Outputs
Per run: `out.rev9` (keepers share, mean rung, years to half-coverage, band loss events, debt flows, top lineage share of gifts, marks, series every 25 y of keepers, seed-lineage share, bands holding keepers) and `out.rev8.lc` (lifetime contacts). Windfall effect on complexity per person against the no-windfall cell paired by seed.
