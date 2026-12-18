# River vs Coast, run 3: other learner rules, a drying what-if, and stasis with convergence

Pre-registration: `docs/prereg/river_coast.md`, Amendments 2 and 3 (Amendment 2 was written before any run 3 outcome;
Amendment 3 records choices made after reading step 1 and step 2). Code: `models/river_coast/` (`rc.py`, `mc_run3.py`,
`analyze_run3.py`). The 4 unit tests pass and the run 2 worlds still reproduce exactly. Tables: `results/river_coast/tables_run3_s1.md`,
`tables_run3_s2.md`, `tables_run3_s3.md`. Raw worlds (4,520, 20 seeds a cell) are not committed. Model years are not calibrated.
Thresholds are descriptive. Effect sizes come first and near-misses are listed.

Labels: **[R]** result scored as pre-registered. **[A]** an assumption built into the model. **[PH]** post hoc.

**What this is not.** The drying scenario is a what-if about rigid and predictive ways of life. It is not a model of the Oman event.
I know the Rose and others 2026 paper (Science) only from a news summary, and Groucutt's criticisms (surface finds may not belong with the dates,
possible local invention, recurrence across regions) only as relayed to me. The archaeological contrast between the Nile and the coast is still partly
an effort and preservation artifact.

## Short answer

1. **Step 1, learner rules.** Nile above coast on fidelity holds under all three rules, but it shrinks a lot under prestige-weighted teaching (coast
   minus Nile in level held: -1.33 top-chase, -0.25 prestige, -0.89 gap). The coast flickering less than the Nile mostly goes away: it is
   -0.06 (interval -0.11 to -0.01) under the old rule and about zero under both new ones. **Mixing hurt on the coast under every rule**
   (-1.5, -0.9, -0.9 levels). So the chase rule was not the whole story there. On the Nile, more contact helped under the old rule and the gap rule
   (+0.47, +0.36) and **hurt under prestige (-0.53)**. Prestige is the rule that turns the Nile mixing result around. **[R]**
2. **Step 2, drying what-if (prestige rule).** Drying with half the patches lost and food down 30% already wiped out the old lineage in every world, in
   both ways of life. The rigid-faithful way kept some knowledge (level held 0.87 on the river, 0.70 on coast contact) and the predictive way kept almost none
   (0.07 and 0.00). Whether the population survives depends mostly on how correlated the bad years are, not on the way of life: on the river line
   (bad years shared by all bands) survival in the severe case is 50 to 60%, on coast contact (bad years local) 80 to 100%. A different lineage was alive at the end in
   40 to 60% of rigid worlds and almost none of the predictive worlds. But rigid worlds also swap lineages without any drying (85 to 95% in the control). **[R]**
3. **Absorption (Stringer's idea) is nearly undetectable in this model**, for a boring reason: by the time a new wave arrives, the old lineage is mostly gone, and where it is
   present a few percent of holders carry it 200 years later. **[R, post hoc timing]**
4. **Stasis.** A transparent method (learners climb one step at a time) keeps level 4 or more in 100% of worlds for 6,000 years at every innovation rate. But it does not stay at
   level 4: it ratchets to 9 or 10. A hard-to-learn (opaque) method loses level 4 in 85 to 100% of worlds at every innovation rate, including x0.02. So very low innovation does not give
   multi-millennium stasis, and transparency gives persistence plus growth, not stasis. **[R]**
5. **Convergence.** When innovation is active, almost all persistence of the style is unbroken descent (share 0.9 to 1.0). Repeated reinvention carries a meaningful
   share only when innovation is near zero and the style attractor is strong (up to 0.37 of style-N years). Buried dated pieces cannot tell the two
   apart (AUC 0.49, interval 0.39 to 0.59), but the reinvention group was tiny (29 worlds). **[R]**

## Step 1: do the learner rules change the Nile-coast story?

Design: 3 rules x m {2, 3.3} x marks {0, 0.4} x 6 cells x 20 seeds = 1,440 worlds, 1,500 years, flood noise on, no crash. Paired differences with
bootstrap 95% intervals. "Mixing" = high minus low contact (Nile: c_riv 0.9 against 0.1; coast: c_low 0.3, 2 gatherings a year, 10 bands against c_low 0.05, 0.1 a year, 3 bands).
Rules: top (chase the top level in the pool, runs 1 and 2); prestige (draw a teacher level weighted by how many hold it and how high it is); gap (aim at the top but the teaching
boost falls by 0.6 for each extra level to learn). **[A]**

| Level held by half the people | top | prestige | gap |
|---|---|---|---|
| Nile | 3.09 (2.84 to 3.33) | 3.68 (3.28 to 4.08) | 2.18 (2.02 to 2.35) |
| coast | 1.75 (1.56 to 1.96) | 3.42 (2.99 to 3.88) | 1.29 (1.18 to 1.41) |
| **coast minus Nile (fidelity)** | **-1.33 (-1.49 to -1.18)** | **-0.25 (-0.33 to -0.18)** | **-0.89 (-1.05 to -0.74)** |
| Nile mixing (high minus low) | +0.47 (+0.29 to +0.66) | **-0.53 (-0.64 to -0.42)** | +0.36 (+0.19 to +0.53) |
| coast mixing (high minus low) | -1.48 (-1.72 to -1.24) | -0.87 (-1.01 to -0.74) | -0.91 (-1.11 to -0.71) |
| Nile with isolation shocks, minus none | -0.56 (-0.70 to -0.41) | +0.03 (-0.05 to +0.11) | -0.43 (-0.57 to -0.28) |
| coast with isolation shocks, minus none | +0.67 (+0.51 to +0.83) | +0.30 (+0.19 to +0.40) | +0.69 (+0.52 to +0.88) |

| Flicker (SD of the top level) | top | prestige | gap |
|---|---|---|---|
| **coast minus Nile** | **-0.06 (-0.11 to -0.01)** | +0.01 (-0.04 to +0.06) | -0.01 (-0.06 to +0.04) |

- **Fidelity (Nile above coast):** holds under all rules. Prestige makes it small, and coast level held rises from 1.75 to 3.42 under prestige, so the earlier large gap was partly the chase rule.
- **Flicker (coast below Nile):** a small effect that only exists under the old rule. Near-miss for the other two (interval spans zero). Method life and new-method counts are in the tables file: coast methods live shorter than Nile methods under every rule (-35, -22, -25 years).
- **Mixing hurts:** coast yes under all rules. Nile: only under prestige. Isolation shocks help the coast under every rule. The "more contact hurts" result is therefore not just the chase rule. A second cause is likely in how
  my gatherings pull many bands into one pool, with many more bands' innovations to chase and a pool crowded with teachers of different levels. I did not test that. **[PH]**
- Prestige is the rule I used next. Reasons: it removes the chase, its Nile and coast fidelity are close, its mixing results are the most consistent across regimes, and prestige-biased learning is the usual way cultural learning is modelled. That choice was made after seeing the results, so it is post hoc. **[PH]**

## Step 2: the drying what-if (prestige rule)

Aridity rises from year 400 over 300 or 1,000 model years, then stays. Moderate: half the patches abandoned, food down 30%. Severe: 80% abandoned, food down 50%. In both: contact down by up to 90%,
flood variability doubled. **[A]** Two ways of life: **rigid-faithful** (free river cue, no marks, teaching boost 3.3, innovation x0.25) and **predictive** (moon counting cue, marks 0.4, boost 2, innovation x1), each on river
or coast contact, 20 seeds a cell. "Old method" = a lineage live (3 or more holders at level 2 or more) in the year before drying. Control = no drying.

| Drying over 300 years | pop survives | old method survives | different lineage live at end | level held, last 200 y | pop at end (of 100) |
|---|---|---|---|---|---|
| control, rigid, river | 1.00 | 0.15 | 0.85 | 3.19 | 100 |
| control, predictive, coast | 1.00 | 0.75 | 0.25 | 4.68 | 100 |
| moderate, rigid, river | 1.00 | 0.00 | 0.40 | 0.87 (0.43 to 1.41) | 31 |
| moderate, rigid, coast contact | 1.00 | 0.00 | 0.40 | 0.70 (0.35 to 1.08) | 29 |
| moderate, predictive, coast | 1.00 | 0.00 | 0.05 | 0.07 (0.00 to 0.18) | 28 |
| moderate, predictive, river contact | 1.00 | 0.00 | 0.00 | 0.00 | 30 |
| severe, rigid, river | 0.55 (0.34 to 0.74) | 0.00 | 0.00 | 0.00 | 5 |
| severe, predictive, coast | 0.85 (0.64 to 0.95) | 0.00 | 0.00 | 0.00 | 5 |
| severe, rigid, coast contact | 1.00 (0.84 to 1.00) | 0.00 | 0.00 | 0.00 | 8 |
| severe, predictive, river contact | 0.60 (0.39 to 0.78) | 0.00 | 0.00 | 0.00 | 5 |

Wilson 95% intervals for 20 worlds are wide: 0.00 means 0 of 20 (0.00 to 0.16), 1.00 means 20 of 20 (0.84 to 1.00). Full tables, with 1,000-year drying and all four ways, in the tables file.

- **Population survival** depends on the flood correlation, not the way of life. Severe, 300-year drying: river line (shared bad years) 0.55 and 0.60, coast contact (local bad years) 0.85 and 1.00. The cross arms show this: rigid on coast contact beats rigid on the river line.
  This is a model feature: I tied flood correlation to the contact geometry. **[A]** With 1,000-year drying: 0.60, 0.50 (river) against 0.85, 0.80 (coast).
- **The old method** was gone at the end in every drying world. It is also gone in 85 to 95% of rigid worlds without any drying, because rigid worlds turn lineages over every 100 to 300 years. The informative comparison is the predictive way: control 0.75 (0.60 for river contact), drying 0.00.
  Drying costs the predictive way its method. It costs the rigid way a method it was already likely to lose.
- **Time to losing the old method** (in worlds that lost it): control 222 to 276 years, moderate drying 208 to 256, severe 159 to 188. Drying speeds the loss by 15 to 35%, not more.
- **Knowledge kept:** rigid-faithful holds more through drying (level held 0.70 to 0.87 against 0.00 to 0.07 under moderate drying). Likely reason: boost 3.3 and short chains are easier to rebuild with few teachers, while the predictive way's chains need marks and many teachers. I did not test that. **[PH]**
- **A Mudayyan-like break** (population survives, old lineage gone, a new lineage live): 40 to 60% of rigid worlds under moderate drying, 0 to 10% of predictive. But with no drying rigid worlds do the same (85 to 95%). So this model produces "a different lineage after drying" mainly because rigid lineages turn over anyway.
  No intermediate form is modelled, so the break only means a different lineage. It does not reproduce the 272-site pattern. **[A]**
- Under severe drying, 80% of patches are gone and ending populations are about 5 to 8 people. Nothing meaningful is held at the end whatever the way of life.

**Stringer absorption.** A new wave at level 4 refills the empty patches. Pre-registered timing (200 years after the drying ends): in almost no world did the old lineage still exist when the wave arrived (3 of 320 worlds with any).
Post hoc timing (wave arrives at the end of the drying ramp, 320 worlds): the old lineage exists at arrival in 4 to 11 of 20 worlds for moderate, 300-year drying, 0 to 4 of 20 for severe or 1,000-year drying.
200 years later the old lineage carries 0 to 16% of the holders, and its top level is 0 to 25% of what it was at arrival. Where the old lineage was present, in only 3 of the 36 worlds where it existed at arrival was any old-lineage holder left.
So in this model, absorption leaves almost nothing of the old population's skill steps. It does not say genetics could not see it. **[R, timing PH]** The new wave arrives with level 4 and a new lineage tag, so a merged pool prefers the newcomers' method by construction. **[A]**

## Step 3: stasis, with convergence

6,000 years. Everyone starts holding level 4, style N, lineage 0. Nile (c_riv 0.4) and coast (low mixing), prestige rule, m = 2, 20 seeds a cell. Innovation x1, x0.1 or x0.02 of the run 2 rate. Independent invention: each band-year, chance 0.0005 that someone
invents a level-4 method from nothing, style N with chance p_attr (0.1, 0.5, 0.9). An innovation step inherits its parent's style with chance 0.9. **[A]** One control per cell with no independent invention.

- **Opaque method:** level 4 or more still held by half of people at the end in 0 to 15% of worlds (Nile 0.10 at best, coast 0.15 at best, x0.02 with no independent invention). Lost within about 200 years in every world (the "first year below" is 200, the earliest year I count).
  Lowering innovation does not help, because the loss is a learning problem: newcomers cannot learn a 4-step opaque chain at m = 2 (E3), not an innovation problem. **[R]**
- **Transparent method:** held at the end in 20 of 20 worlds in every cell. But the top level ends at 10 (innovation x1 and x0.1) and 8.9 to 9.0 (x0.02). It is persistence with growth. A transparent method with no innovation was not run. **[R]** I do not have a case that shows one fixed method for thousands of years.
- **How much persistence is unbroken descent?** Style N lives in 48 to 100% of years. Where it persists, the descent share is 0.88 to 1.00 in all but one family of cells: opaque, x0.02, strong attractor (p_attr 0.5 or 0.9), where independent roots carry 0.33 to 0.37 on the coast and 0.12 on the Nile.
  The reason is that independent inventions need the same learning as everything else and mostly die. **[R]**
- **Convergence is hard to detect from samples.** From each world I drew 60 pieces, about 10% buried and dated (on average 6 buried pieces), the rest undated surface finds. Largest gap between buried dates: 2,431 years in mostly-unbroken worlds, 2,358 in mostly-reinvented, AUC 0.49 (0.39 to 0.59). 833 worlds were mostly unbroken and only 29 mostly reinvented.
  The reinvented group is too small to be sure of anything. I did not reuse `dig()` from the P18 model, which is built for coastal sea-level histories. This sample is my own cheap version. **[A]**

## What this means for the original question

- Contact structure alone does not give multi-millennium stasis, with opaque or transparent methods and with very low innovation. Something that makes a method easy to relearn and keeps its form fixed is missing from this model.
- Fidelity differences between Nile and coast shrink under prestige-weighted learning, so part of the earlier gap was an artifact of the chase rule. The Nile still holds more.
- Under drying, a rigid-faithful way of life holds on to more than a predictive one, but both lose the old method. A shared bad year, as on a single river, costs lives more than the way of life does.
- Nothing here can say whether the Oman Nubian method vanished through drying, absorption, or convergence. It shows what these mechanisms would look like in a toy.

## Near-misses

- Flicker, coast below Nile: -0.06 (interval -0.11 to -0.01) under the old rule only.
- Nile fidelity gap under prestige: -0.25 (-0.33 to -0.18), small against a mean of 3.7.
- Reinvention share: large only in a corner (opaque, x0.02, strong attractor).
- AUC for telling unbroken from reinvented: 0.49 with 29 worlds on one side.

## Assumptions that move results

- Prestige weight (exp of 0.5 per level) and the gap decay (0.6) are typed in. **[A]**
- Flood correlation is tied to the contact geometry (river 0.9, coast 0.1). It drives the survival difference. **[A]**
- Abandoned patches are emptied, not moved. People who retreat are not added to refuges. **[A]**
- The new wave arrives at level 4 with a new lineage tag and the learner copies tags from the best band in the pool. **[A]**
- "Lineage" is a tag copied from the best band, not a continuous tradition. Lineage turnover in the control is the main reason the rigid arm shows breaks without drying. **[A]**
- The "first year below" metric starts at year 200, so its 200 only says "lost by then".

## Post hoc and cuts

- Prestige chosen after step 1. Wave timing arm added after step 2 (Amendment 3). Step 3 "unbroken" measure fixed after a first run counted descendants as reinvention (Amendment 3, first run discarded).
- Step 2 and step 3 have no isolation shocks or crash. No grid cuts for load: the 1-minute load stayed under 9, so 6 workers ran throughout.
