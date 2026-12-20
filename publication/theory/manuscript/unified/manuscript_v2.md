# The Ecology of Cumulative Technological Knowledge

## A Many-Model Approach to Learning, Specialization, and Cultural Continuity

**Dr. Trey Menefee**  
Working Paper · December 2026  
Code & verified archives: `github.com/TreyModels/pinnacle-point-models` (`explore/ecology-acquisition-theory`)

---

## Abstract

How can a small community preserve a technology when no one person knows the entire recipe? I compare models of individual learning, reusable skills, workshop traces, early practice, and collective production. I distinguish how often a group can make a tool from whether it ever loses that ability. In simulated groups of 40 people assigned to six specialties, the group could produce the complete technology in 98.7% of late years without extra early practice. Yet only 15% of groups maintained that ability through all 1,000 model years. Ten years of supported practice raised uninterrupted capability to 87% when skilled young people could contribute and to 30% when only adults could contribute. In groups of 25, early practice reversed the ranking of assigned specialists and teams learning skills in a fixed order. The reversal disappeared when teams could direct learning toward scarce skills. Training backups protected continuity when skills were affordable to maintain, but could reduce it when practice demands exceeded available time. Reconstructed Paleolithic craft repertoires illustrate how shared skills can reduce the hardest learning step. These comparisons identify conditions under which groups can preserve or recover complex technologies. They leave prehistoric population sizes and learning rates open to independent estimation.

---

## 1. Introduction

A Pleistocene child did not wake up one morning and invent a bow-and-arrow set from scratch. They already knew how to twist plant fiber into cordage for nets and snares, how to scrape a straight wooden shaft, and how to tend a fire that tempered resin and ochre into adhesive. Each of those everyday crafts was useful on its own. Together, they turned an almost impossible leap into a sequence of manageable steps.

Now look at the same problem from the side of a small foraging band. A group can make a tool almost every year and still lose the ability to make it several times in the lifetime of the group. A missing skill can be learned again. The difference between keeping a tradition going and recovering it after a gap is the cleanest way into the puzzle of cumulative culture.

Imagine that only one person in a band knows how to prepare a compound adhesive. Adding more people helps if somebody can learn the recipe before that expert dies. Giving a young apprentice extra time to practice helps sooner if the group can actually use the apprentice's work. Training a second experienced maker provides insurance against sudden loss, but keeping two demanding crafts current takes time. These everyday distinctions explain why adding people, buying early practice, and cross-training backups sometimes substitute for one another and sometimes fail together.

Three major research traditions have tried to explain how small human societies built and kept complex technologies. Demographic models emphasize group size and social connectedness (Henrich, 2004; Powell et al., 2009). Capability-network and economic-complexity theories emphasize shared intermediate skills, physical cues left at workshops, and distributed specialization across minds ("personbytes"; Hidalgo, 2025; Hidalgo & Stojkoski, 2025a, 2025b). Human life-history theory emphasizes our unusually long, adult-provisioned childhood and juvenile learning window (Kaplan et al., 2000; Smith et al., 2010). Because each tradition usually builds its own stylized model, they rarely meet on the same computational ground.

I use several simplified models because the same question changes meaning across scales (Page, 2018). A larger population can increase the chance that somebody discovers a technique while leaving each person's chance of mastering it almost unchanged. When production requires complementary specialists, the same increase in population can prevent interruptions. I use disagreement between models to identify which assumptions account for these differences.

---

## 2. Learning Mechanics, Thresholds, and Outcomes

### 2.1 How an opaque recipe is learned

Consider a multi-step craft—such as heat-treating silcrete, mixing a compound ochre adhesive, or assembling a hafted weapon—where each hidden step has `V = 5` plausible settings and only one works. If a newcomer must guess three hidden steps at once with no feedback on which step went wrong, there are `5^3 = 125` combinations, requiring an average of 63 attempts. If those three steps are split across three reusable stepping-stone crafts that each pay off on their own, the learner searches `5 + 5 + 5 = 15` combinations at most—averaging 9 attempts instead of 63 (and at most 15 instead of 125).

What governs whether a craft is learnable is therefore not its total step count, but its **minimum-bottleneck jump (b∗)**: the largest single leap of unlearned hidden steps a learner must clear along the easiest available path through the group's existing crafts.

In the baseline individual-learning engine, an agent gets A = 12 attempts per model year, draws from a finite personal acquisition budget (budget = 100, with each attempt costing 0.1 per step and a failed attempt costing its own effort again, f = 1), and retires from a craft for a 5-year cooldown if the budget runs out. A skilled mentor multiplies learning progress (m = 2, anchored to experimental stone-flaking benchmarks of roughly 2.0x–3.3x; Morgan et al., 2015; Cataldo et al., 2018) while drawing on a finite per-adult cap of three teaching slots (cap = 3). Figure 1 summarizes the four ecological levers that alter this baseline search: teaching, reusable stepping-stone skills, informative physical workshop traces, and persistent places where traces renew over time. A fifth lever—ten years of supported early practice (tau = 10)—operates across the life cycle rather than inside a single camp.

![Figure 1](FIG1)
**Figure 1.** The baseline opaque-recipe learning problem and the four ecological levers that reshape it at the camp level: teaching (`m`), reusable stepping-stone skills (lowering b∗), informative physical traces left at workshops, and persistent places where traces renew rather than decay. Extended early practice (`tau`) acts across the life cycle by adding supported juvenile attempts while holding expected lifespan constant.

### 2.2 Outcome glossary

Because different models track different aspects of survival, every result below specifies its denominator, observation window, and treatment of young holders:

- **Prevalence (all ages vs. adult prevalence):** The share of living group members who hold a skill, averaged over the final 500 model years (`y = 500–999`). Where young learners (`age < 10`) are present, I distinguish all-age prevalence from **adult prevalence** (`age >= 10`), because holding a skill early in life shifts the denominator.
- **Availability:** The share of the final 500 model years in which the group can produce the complete multi-part technology (every required specialty held by at least one member before that year's deaths). Availability allows gaps that end through relearning.
- **Continuity (uninterrupted capability):** The share of simulated histories in which no year across the entire 1,000-year run lacks a required skill. A group can achieve 98% late availability and still fail continuity repeatedly.
- **Majority criterion:** Whether mean late prevalence reaches at least 50%. In the archived single-head trap experiment (Test 1), the legacy `persist` flag combined continuity and the majority criterion; below I report the underlying components directly rather than calling minority knowledge extinct.

---

## 3. Capability Cliffs, Population Scale, and Mentor Crowding

Technologies seldom exist in isolation. Figure 2 contrasts a shared craft network—where a net, a snare, a matched-complexity spear, and a bow reuse common components such as cordage, shafts, and adhesive—against a disjoint network where the target bow uses separate, non-transferable copies of every component. Both networks contain the same nominal target complexity, yet their minimum-bottleneck jump differs sharply.

![Figure 2](FIG2)
**Figure 2.** Left: a shared capability network in which everyday crafts (net, snare, matched-complexity spear) lower the hardest single jump (b∗) required to reach the target bow. Right: a disjoint network in which the target bow shares no transferable parts with the auxiliary crafts, leaving the learner facing a steep opaque cliff.

To test demographic scale, bottleneck height, and supported early practice inside one controlled architecture, I ran a prospective 4,800-world grid (Test 1: b∗ in `{2, 3, 4, 5}`, band sizes `N` in `{25, 50, 100, 200}`, empty vs. endowed starts, and three practice schedules: no extra practice `tau = 0`, free 10-year support `tau = 10 free`, and slot-costed 10-year support `tau = 10 moderate`, where each supported youth debits one of a skilled adult's three teaching slots). All runs hold expected adult learning lifespan constant at `45.5` model years (`q_a(10) = 0.9751` vs. `q_0 = 0.9780`) so a longer childhood does not smuggle in extra lifetime. In the simulation code, a supported youth receives `bonus = 12` extra attempts per year on top of the standard `A = 12` budget-charged attempts (`24` attempts per year total; see Appendix B.6).

![Figure 3](FIG3)
**Figure 3.** Single-head capability traps and three-mechanism comparison (Test 1, 4,800 worlds). Panel A: mean late all-age prevalence across bottleneck heights `b∗ = 2` to `5` under no extra practice, free early support, and slot-costed early support. Panel B: empty vs. endowed starting states converge to similar late-period means across all 48 paired cells (`+0.04 pp` mean difference).

Three findings stand out:

1. **A sharp structural cliff between b∗ = 4 and b∗ = 5—without permanent starting-state traps.** Dropping the hardest leap from `b∗ = 5` to `b∗ = 4` raises all-age late prevalence by **+43.1 to +61.6 percentage points** (and adult prevalence by `+43.1` to `+70.8` pp). Across all 48 empty-versus-endowed contrasts, starting states converge to similar late-period means (mean difference `+0.04` percentage points, range `−0.45` to `+0.70` pp) because periodic 5-year retries and unassisted adult discovery (`3.2%` per episode even at `b∗ = 5`) prevent an absorbing zero-capability trap. Crucially, `b∗ = 5` is a **low-level minority regime**, not extinction: in the endowed 200-person baseline at `b∗ = 5`, **100%** of runs retained at least one skilled holder throughout all 1,000 years, while **0%** reached majority mastery. Across all five-step conditions, **98.17%** of runs reached 10% late prevalence and **1.50%** reached 25%.
2. **Group size stabilizes rare skills rather than lifting individual mastery.** Increasing band size from `N = 25` to `N = 200` leaves stationary single-head prevalence nearly flat (`−0.71` to `+0.26` pp), because each learner still faces the same individual `5^(b∗)` search space and mentor capacity scales linearly with `N`. This discrete search setting omits the continuous skill-variance and best-model extreme-value copying central to Henrich (2004). Even here, however, larger bands dramatically cut stochastic loss: at `b∗ = 5`, average time to first discovery falls from `18.5` years (`N = 25`) to `1.6` years (`N = 200`), and the share of endowed worlds that never drop to zero holders rises from `18–58%` at `N = 25` to `100%` at `N = 200`.
3. **Mentor-slot crowding creates a sharp threshold interaction.** Near the cliff (`b∗ = 4`, empty `N = 25`, free support), ten years of supported practice lifts all-age prevalence from **57.77% to 76.49%** (`+18.72` pp) and adult prevalence from **57.77% to 88.20%** (`+30.43` pp). Because skilled mentors are abundant at `b∗ = 4`, youth support consumes only **9.7–10.1%** of adult teaching slots, so slot-costed support preserves the full gain. Past the cliff (`b∗ = 5`), only about 15% of people hold the prerequisite skill, so youth care consumes **34.1–51.6%** of all adult teaching slots—erasing the teaching multiplier and cancelling the juvenile lift (**0 out of 8** slot-costed contrasts are statistically positive; all 95% CIs span zero).

---

## 4. Residence, Workshop Traces, and Endogenous Surplus

Skills also leave physical traces—cores, debitage scatters, hearths, broken shafts, and ochre-processing kits—at repeated camp sites. How does residential mobility interact with workshop traces and early practice?

Across a 28,800-world validation suite (and 4,800 calibration worlds), two mechanisms emerge clearly:

1. **The residence paradox: arrival survival vs. occupied-year cues.** Staying ten years at a camp (high tethered site fidelity rather than literal uninterrupted sedentism) crushes the chance that an old trace survives until the next return (`0.395` under annual moves vs. `0.002` under 10-year stays). Yet while the band is actually living at camp, fast-renewing traces accumulate quickly, doubling occupied-year clue availability (`0.395 → 0.786`) and lifting mastery from **47.1% to 96.7%**. When trace renewal scales with the fraction of skilled adults rather than a fixed rate, annual mobility collapses (`45.9% → 6.9%`) while 10-year site fidelity holds steady at `96.4%`.
2. **Mobile workshops and early practice reinforce each other.** Under annual moves with fast-renewing traces (`rho = 0.5`), ten years of early practice raises all-age prevalence from **73.4% to 86.5%** under strict support costs (`+13.1` pp; adult prevalence rises **73.4% to 95.1%**; free-support interaction `+8.84` pp). Under slow-renewing decadal stays, early practice pushes all-age prevalence from `49.9%` (`54%` strict continuity) to `59.5%` free / `58.9%` strict (`68.2%` / `67.7%` adult prevalence) and **100% continuity**.
3. **Grants offered vs. attempts actually used.** In the annual fast-trace free-support condition, supported youths (`86.7%` all-age prevalence) beat both a population-wide adult grant (`C1`, `74.3%`) and an unskilled-adult apprenticeship (`C2`, `76.5%`). Cohort accounting shows why: although `C1` received equal grants per birth (`114.16` vs. `114.18`), youths actually *used* far more extra attempts (`59.94` vs. `10.70` for `C1` and `22.06` for `C2`) because many adults had already mastered the craft or died before spending their grants. Two code-level caveats qualify these controls: in `C1`, slot-costed runs debit adult slots during juvenile years while paying grants to adults; and in the archived `C2` code, `apprentice_eligible()` did not exclude adults locked in 5-year retry cooldown, wasting 34–42% of `C2` apprenticeship years (patching that check in a 50-seed sensitivity test lifts decadal slow-trace `C2` continuity from `84%` to `92–94%`, narrowing the gap while leaving Youth at `100%`). Furthermore, because the `tau = 10` schedule simultaneously changes annual practice speed, age of adult participation, and age-specific mortality while holding expected lifespan fixed, these contrasts do not isolate a biological learning advantage or explain why prolonged childhood evolved.

![Figure 4](FIG4)
**Figure 4.** Mobile workshop traces and endogenous surplus financing. Panel A: all-age prevalence under annual moves with and without informative traces (v3 validation, 28,800 worlds). Panel B: funded youth-years in the endogenous-surplus follow-up (Test 2b, 7,200 worlds) as per-youth food cost rises from 0 to 350 surplus units across disjoint (`b∗ = 5`), intermediate (`b∗ = 4`), and shared (`b∗ = 3`) networks.

### 4.1 Stepping-stone crafts finance early practice

If a band must feed supported youths out of its own foraging surplus—a mechanism inspired by economic-complexity models of output reinvestment (Hidalgo & Stojkoski, 2025b), though not a formal equivalence to their Riccati differential equations—shared crafts pay the bills. In a 7,200-world binding-cost follow-up (Test 2b, which evaluates food-surplus constraints *instead of* mentor-slot crowding; zero-cost baseline specified in Appendix B.5), low youth costs (`<= 60` units, Test 2) almost never bind (`0.004%` unfunded across all runs, `0.006%` among paid cells). Once youth costs reach 150–350 surplus units (`32.3%` unfunded overall at cost 350, reaching `62.1%` unfunded in disjoint 25-person bands; Figure 4B), shared stepping-stone crafts (`b∗ = 3`) fund **+27.0 pp** (`N = 25`) to **+29.5 pp** (`N = 100`) more youth-years than disjoint networks. Adding a 3× target-tool surplus bonus at `b∗ = 4`, cost 350 expands funded youth-years by **+25.8 pp** (`N = 25`) and **+30.7 pp** (`N = 100`), lifting mastery by `+5.2` to `+5.8` pp (positive bonus × scaffold interaction of `+4.4` pp at `N = 25`—peaking at `+5.5` pp at cost 250—and `+4.9` pp at `N = 100`).

---

## 5. Specialization, Continuity, and the Cost of a Backup

Complex prehistoric technologies—a bow-and-arrow set, a tailored hide garment, a composite harpoon—rarely depend on a single recipe. They require complementary specialties. If any one required specialty disappears from the band, the complete product cannot be made (the weak-link or O-ring bottleneck; Kremer, 1993; Hidalgo & Stojkoski, 2025a).

### 5.1 Development experiment vs. 200-seed pooling follow-up

In an initial 50-seed development experiment (Test 3, 9,000 worlds, six four-step modules), I compared **assigned specialists** (each learner masters one scarce module and pools with teammates) against **solo generalists** (a single individual must hold all six modules alone). In tiny 10-person bands, specialists suffered severe weak-link fragility (`7.9%` late availability vs. `49.2%` for solo generalists). At `N = 25`, ten years of supported practice flipped the winner: assigned specialists rose from `83.4%` to `98.3%` (`97.4%` slot-costed), overtaking solo generalists (`88.1% → 90.9%`; `89.2%` slot-costed) because individual specialist mastery jumped from `63%` to `90%` while all-six solo mastery rose only from `9%` to `13%`. At `N = 50`, no-support uninterrupted continuity was **76%** for assigned specialists versus **62%** for solo generalists (rising to `100%` vs. `70–74%` with supported practice).

Crucially, however, banning generalists from pooling complementary skills stacks the deck in favor of specialists, and high late availability at `N = 25` (`97–98%`) hides frequent temporary gaps (`0–4%` uninterrupted continuity). To test what survives under fair team pooling, explicit adult-only production rules, and strict 1,000-year continuity, I ran a fresh 200-seed follow-up suite (47,920 runs in the latest study, plus 22,200 finer band-size runs and 33,750 earlier controls; all slot-costed support throughout; paired 5,000-resample bootstrap intervals).

> When teams could pool knowledge, a group of 25 assigned specialists could make the product in **82.69%** of late years without extra practice, compared with **87.97%** for learners following a fixed sequence (`−5.28` pp). With early practice paid for in teaching time, the corresponding figures were **97.31%** and **91.44%** (`+5.87` pp). The relative advantage shifted by **+11.15 percentage points** (95% paired bootstrap interval `9.05` to `13.27`). With adult production alone, the supported difference vanished at **−0.12 points** (`−1.37` to `1.12`). When unrestricted learners instead targeted scarce skills, they covered all specialties in **100%** of observed late years under both schedules.
>
> In 40-person groups of assigned specialists, supported practice raised average late availability from **98.74%** to **99.95%**. The proportion of groups that never experienced a gap across all 1,000 years rose from **15%** to **87%** (difference **+72 percentage points**, 95% interval `65` to `78.5`). Restricting production to adults reduced the supported continuity figure to **30%**. Presence of the necessary skills was counted before each year's deaths, and a gap could end through relearning.

![Figure 5](FIG5)
**Figure 5.** Fair team-pooling and continuity comparisons (200 runs per condition, slot-costed support). Panel A: late availability at 25 people across assigned specialists, fixed-sequence pooling teams, and flexible scarce-skill learners, showing both all-ages and adult-only production. Panel B: uninterrupted 1,000-year continuity at 40 people (with 95% Wilson intervals), where early practice lifts assigned specialists from `15%` to `87%` (or `30%` if only adults contribute).

Two lessons follow directly from Figure 5. First, availability (`98.7%`) is not continuity (`15%`): a band can produce a tool in almost every year and still lose a specialty several times per millennium. Second, the headline claim that prolonged childhood establishes the universal superiority of rigid specialization must be narrowed. Supported early practice powerfully stabilizes a vulnerable division of labor—especially if skilled adolescents can contribute to production—yet letting learners monitor what the group lacks and acquire overlapping scarce skills matches or outperforms rigid role assignment whenever that social information is accurate and free.

### 5.2 How many people are enough?

There is no single population threshold that guarantees cultural continuity across technologies. Figure 6 plots uninterrupted 1,000-year continuity against group size for `2, 6, 12, and 20` four-step specialties (`200` runs per point, Wilson 95% intervals), and Table 1 lists the first tested band size reaching 90% continuity across all eight complexity levels.

![Figure 6](FIG6)
**Figure 6.** Uninterrupted 1,000-year continuity as a function of group size for 2, 6, 12, and 20 four-step specialties (assigned roles, slot-costed support, 200 runs per point with 95% Wilson intervals). Dashed lines show adult-only production under supported practice; horizontal dotted line marks 90% continuity.

**Table 1.** First tested group size reaching 90% uninterrupted 1,000-year continuity (four-step specialties, assigned roles, all skilled ages contributing, 200 runs per point). Coarse grid values are observed crossings, not exact cutoffs.

| Four-step specialties | No extra practice | Supported practice (all ages) |
|---:|---:|---:|
| 2 | 18 | 14 |
| 4 | 44 | 28 |
| 6 | 66 *(finer sweep: 58)* | 42 |
| 8 | 88 | 56 |
| 10 | 110 | 90 |
| 12 | 132 | 108 |
| 16 | 176 | 144 |
| 20 | 260 | 180 |

For six four-step specialties, the coarser sweep crossed 90% continuity at 66 people without support and 42 people with support (the finer earlier sweep crossed at 58 and 42). At 42 people with support, observed continuity is `92.5%` (95% Wilson interval `88.0%–95.4%`, which includes `90%`). In the five-step stress test (`b∗ = 5`), **no run** maintained uninterrupted continuity at any tested size. These curves show how strongly the required band size scales with the number of distinct crafts; they must never be read as an empirical prehistoric minimum of 42 people.

### 5.3 The cost of a backup

If losing a single specialist breaks production, why not cross-train everyone in a second backup craft? Table 2 compares flexible one-skill learners against flexible two-skill learners in 40-person bands with supported practice under two distinct maintenance regimes.

**Table 2.** Backup-skill continuity at 40 people with supported practice (flexible scarce-skill targeting, 100 runs per condition, 95% Wilson intervals). The two scenarios use separate forgetting and practice-time assumptions and do not locate an empirical break-even cost.

| Maintenance regime | 1 flexible skill | 2 flexible skills (backup) | Adult-only continuity (2 skills) |
|---|---:|---:|---:|
| Modest upkeep + 1% annual loss (`mid`) | **32%** (24–42%) | **97%** (92–99%) | 76% |
| Upkeep exceeds ordinary practice (`highoverload`) | **91%** (84–95%) | **75%** (66–82%) | 21% |

When keeping a backup craft current is affordable (`mid`: 1% annual skill loss plus modest refresher and switching costs), moving from one flexible skill to two lifts uninterrupted continuity from **32% to 97%**. In a separate exploratory regime (`highoverload`) where maintaining two crafts exceeds ordinary annual practice time, cross-training *hurts*, dropping continuity from **91% to 75%**. Finally, output and reliability diverge: assigning single-skill workers a hypothetical 50% productivity premium reverses the output ranking of one- and two-skill workers at 25 people with support and no extra costs, without altering learning dynamics at all.

---

## 6. Archaeological Repertoires and Distinguishing Mechanisms

### 6.1 Negative null result on presence-absence toolkits

Testing the minimum-bottleneck solver on the 64 independently coded Pleistocene manufacturing sequences compiled by Paige and Perreault (2024) yields an instructive negative result. Across all 50 post-600 ka sequences, 46 sit pinned to the mathematical floor (`b∗ = 2`) because presence-absence matrices record whether a procedure occurs somewhere in an assemblage without recording how many distinct techniques must be mastered simultaneously. Both a fixed-margin Curveball shuffle (`p = 0.930`) and a count-matched date shuffle (`p = 0.505`) reproduce the exact same floor compression. Presence-absence matrices alone cannot separate bottleneck compression from rising procedural length.

### 6.2 Accessibility in reconstructed craft repertoires

To illustrate how shared organic crafts alter structural accessibility, I applied the exact minimum-bottleneck solver to six published Paleolithic craft reconstructions—from 2.6 Ma Oldowan flakes to 300 ka Schöningen wooden spears, 71 ka Pinnacle Point heat-treated microliths (Brown et al., 2009), 70 ka Sibudu compound adhesives (Wadley et al., 2009), 70 ka MSA hafted spears, and 64 ka Sibudu bow-and-arrow sets (Lombard & Haidle, 2012). Because the solver tracks changes in mastered component sets and does **not** enforce prerequisite ordering within a craft, this exercise is a structural repertoire demonstration rather than a measure of prehistoric trial counts.

![Figure 7](FIG7)
**Figure 7.** Accessibility in reconstructed Paleolithic craft repertoires. Panel A: minimum-bottleneck jump across six craft sets with no shared repertoire (nominal phases), stone and fire alone, and the full reconstructed organic repertoire. Panel B: sensitivity across all 512 equally weighted subsets of organic intermediates for the MSA bow-and-arrow set (holding stone and fire fixed), yielding a median bottleneck of 5 phases.

Three patterns emerge from Figure 7. First, stone-and-fire sharing alone trims the 19-phase MSA bow-and-arrow set only modestly, from 19 to **14** phases. Second, including perishable organic intermediates (ochre kits as documented at 164 ka Pinnacle Point and 100 ka Blombos, Marean et al., 2007; Henshilwood et al., 2011; wooden shafts and cordage, using Schöningen and ~41–52 ka Abri du Maras strictly as preservation-bias existence proxies for Pleistocene organic crafts rather than local precursors to South African MSA sites; Hardy et al., 2020) compresses the full repertoire to **3** phases. Third, because that full repertoire includes intermediate sub-components whose standalone utility is debated, an exhaustive ablation across all **512** subsets of organic intermediates (holding stone and fire fixed) gives a **median bow-and-arrow bottleneck of 5 phases** (Figure 7B). These 512 subsets are a sensitivity check, not historical frequencies, and operational phases are not directly commensurable with simulated five-option search steps. Even with that caveat, omitting perishable organic crafts systematically exaggerates the apparent learning leap of composite tools.

### 6.3 Evidence that could distinguish the mechanisms

How could the archaeological and paleoanthropological record distinguish between demographic scale, shared craft repertoires, workshop persistence, and supported early practice?

- **Novice skill versus inferred chronological age:** Spatial patterning of unskilled knapping refits around master hearths—as at Upper Paleolithic **Solvieux** (Grimm, 2000)—documents apprentice practice directly, but novice motor skill cannot be equated automatically with chronological adolescence.
- **Life-history timing is not uniquely modern:** Fossil dental histology shows prolonged childhood growth emerging in Middle and Late Pleistocene *Homo* (Smith et al., 2010), yet recent evidence from early *Homo* at Dmanisi indicates that extended dental and somatic development evolved in mosaic fashion rather than appearing abruptly with *Homo sapiens* (Zollikofer et al., 2024). Any test of supported early practice must therefore track *how* juveniles are integrated into camp workshops, not merely whether childhood was long.
- **Apparent gaps versus real extinction:** In an earlier excavation-sampling model calibrated to the South African coast (17 dug sites), a continuous skill that never disappeared still produced repeated apparent gaps of 5,000 years or more in **70%** of simulated archaeological records (`RESULTS_p18.md`). Apparent "flickering" in the MSA record is therefore compatible with both genuine local losses and continuous traditions under sparse sampling.
- **Open tests for future work:** The groups modeled here are closed. Seasonal aggregation (where lunar scheduling improved meeting accuracy by 26% at 120-day intervals in earlier runs), coastal dispersal out of Africa, and restoration of missing crafts from neighboring bands remain open hypotheses rather than demonstrated mechanisms of this package.

---

## 7. Discussion and Limitations

Putting demography, reusable craft repertoires, workshop traces, and early practice inside a many-model framework dissolves the false choice between rival single-cause theories. Table 3 summarizes what survives across the models and where each claim depends on unmeasured assumptions.

**Table 3.** Cross-model synthesis of what survives across the simulation suites (`followups/study/synthesis.md` and archived Pinnacle Point reports). Because these suites share a learning engine, agreement tests sensitivity to assumptions rather than providing independent empirical votes.

| Claim | Evidence in this package | Judgment & scope limit |
|---|---|---|
| Larger groups protect knowledge | Prevents specialist-loss gaps as band size rises; flat for single-head mastery past `b∗ = 5` | Must specify whether outcome is individual mastery, local continuity, or regional survival |
| Supported early practice helps | Raises `N = 40` assigned-specialist continuity `15% → 87%` (all ages) or `30%` (adults only) | Depends on task difficulty and whether skilled youths can contribute; does not explain evolution of childhood |
| Rigid specialization wins | Flips `N = 25` availability vs. fixed-sequence teams (`−5.28 → +5.87` pp) | Disappears under adult-only production (`−0.12` pp) or flexible scarce-skill targeting (`100%`) |
| Backup skills insure continuity | `32% → 97%` continuity under modest upkeep; `91% → 75%` under overload | Depends on uncalibrated forgetting and maintenance-time costs |
| Shared organic crafts lower barriers | 512-subset bow-and-arrow median = `5` (range `3` to `14`) | Structural repertoire demonstration; phases are not prehistoric trial counts |

Several limitations bound these conclusions. Model years, attempt budgets, and maintenance costs are hypothetical and uncalibrated to calendar time or measured calories. The `tau = 10` schedule simultaneously doubles annual physical attempts (`24/yr` vs. `12/yr`) while charging `A = 12` to the personal budget and raising adult mortality hazard slightly to keep mean lifespan constant (`45.5` years). Workshop traces are assumed accurate and free to read, whereas companion runs show that noisy or misleading traces quickly erode their own benefit. Flexible scarce-skill targeting assumes free, accurate knowledge of which skills the band currently lacks. Finally, neither availability nor continuity tracks an unbroken lineage of teaching: a band can recover a lost craft through solo relearning.

---

## Appendix A. Model Variables Anchored to the Literature

| Symbol | Meaning | Baseline / Tested Values | Literature Anchor |
|---|---|---|---|
| `N` | Band size (total living members) | `6–260` (core: `10, 25, 40, 50, 100, 200`) | Ethnographic foraging bands (~25–50; Marlowe, 2005; Henrich, 2004) |
| `V` | Plausible settings per hidden step | `5` (one works) | Stylized opaque combinatorial search |
| b∗ | Minimum-bottleneck jump (hardest unlearned leap) | `2, 3, 4, 5` (empirical: `2–19`) | Weak-link capability proximity (Hidalgo, 2025) |
| `A`, `bonus` | Base annual attempts & supported juvenile bonus | `A = 12/yr`; `bonus = 12/yr` (`left = 24/yr`) | Monthly practice cadence; subsidized youth window |
| `c_att`, `f`, `B` | Step attempt cost, failure penalty, personal budget | `0.1/step`, `f = 1`, `B = 100` | Finite foraging-time opportunity cost |
| `m` | Mentor teaching multiplier | `2.0x` (benchmarks: `2.0x–3.3x`) | Stone-flaking experiments (Morgan et al., 2015; Cataldo et al., 2018) |
| `cap` | Shared teaching + youth-support slots per skilled adult | `3` slots/adult/year | Finite adult provisioning and mentoring time |
| `tau` | Supported early-practice window | `0` vs. `10` model years | Extended human juvenility (Kaplan et al., 2000; Smith et al., 2010) |
| `q_0`, `q_j`, `q_a(tau)` | Annual survival probabilities (constant mean life `L = 45.5`) | `q_0 = 0.9780`, `q_j = 0.985`, `q_a(10) = 0.9751` | Constant-lifespan life-history control |
| `rho`, `dwell` | Workshop trace renewal rate & camp residence duration | `rho` in `{0.05, 0.5}`; `dwell` in `{1, 10}` yrs | Persistent places & mobile camps (Marean, 2014) |
| `c_youth` | Surplus food cost per supported youth (Test 2 / 2b) | `0, 10, 30, 60, 150, 200, 250, 350` | Endogenous surplus reinvestment (Hidalgo & Stojkoski, 2025b) |
| `M`, `k_mod` | Number of specialties & hidden steps per specialty | `M` in `{2..20}`, `k_mod` in `{3, 4, 5}` | Distributed personbytes & O-ring assembly (Kremer, 1993; Hidalgo & Stojkoski, 2025a) |

---

## Appendix B. Formal Mathematical Specification

### B.1 Individual Opaque-Recipe Search
An item requiring `k` unlearned hidden steps has search space `S(k) = V^k`. In a discrete search episode without feedback, the cumulative probability of success after `n` effective attempts is `F(n) = min(1, floor(n) / S(k))`. Each physical attempt costs `c_att * k * (1 + f)` against personal budget `B = 100`; when `spent >= B`, the learner abandons the craft and enters a 5-year retry cooldown before starting a fresh episode.

### B.2 Minimum-Bottleneck Accessibility (b∗)
Given a current repertoire bitmask `R` and a candidate craft `j` requiring component set `C_j`, the unlearned jump is `Delta(j | R) = |C_j \ R|`. The minimum-bottleneck jump `b∗(target)` is the smallest integer `b` such that iteratively adding all crafts with `Delta(j | R) <= b` reaches `target` from the empty set—verified identically by monotone fixed-point binary search and exhaustive Dijkstra search. Note that `empirical/directed_chains.py` evaluates unordered component-set jumps (`assembly_extra = 0`) and does not enforce within-craft prerequisite order.

### B.3 Mentor-Slot Conservation
Every skilled adult holds `cap = 3` shared slots per year. Under slot-costed support (`moderate` in Tests 1 & 3; `strict` in v3), each supported youth debits 1 slot before remaining slots are allocated to teaching (`m = 2` multiplier). Per-adult conservation `debit_i + used_teaching_i + remaining_i = cap` with `0 <= used_i <= 3` is asserted every simulated year.

### B.4 Mobile Workshop Traces
At a camp with trace strength `s(y)` in `[0, 1]`, effective hidden steps drop to `h_eff = k * (1 - 0.5 * s(y))`. Occupied camps renew traces at rate `rho` per year; unoccupied camps decay exponentially. In `residence_v3.py`, learners track normalized episode progress `progress_i += (A + bonus) * mult * V^(-h_eff)`, updating `h_eff` as camps move or traces renew.

### B.5 Endogenous Surplus Financing (Tests 2 & 2b)
In Tests 2 and 2b, annual band surplus `S_band(y)` equals the sum of foraging payoffs across all tools held by adults (with target payoff multiplied by `bonus` in `{1, 3}`). When `c_youth = 0` (the zero-cost baseline), all living youths (`age < tau`) are supported unconditionally. When `c_youth > 0`, the number of supported youths is capped at `floor(S_band(y) / c_youth)`. Importantly, Tests 2 and 2b evaluate food-surplus constraints *instead of* mentor-slot crowding: supported youths do not debit adult teaching slots in `test2_reinvestment.py`.

### B.6 Constant Expected Lifespan & Juvenile Attempt Schedule
To prevent extended juvenility from adding extra expected lifetime, adult annual survival `q_a(tau)` solves:

`q_a(tau) = 1 - (q_j^tau) / (L - sum_{a=0}^{tau-1} q_j^a)`  **(B5)**

yielding `L = 45.50185` model years (`q_a(10) = 0.975133` vs. `q_0 = 0.978023`). During supported juvenile years (`age < tau`), each supported learner receives `bonus = 12` extra attempts per year (`left = A + bonus = 24`), while the baseline `A = 12` attempts remain charged against personal budget `B`.

### B.7 Collective O-Ring Availability & Continuity
For a technology of `M` required specialties, annual collective capability is `C(y) = 1` if every specialty `m in {1..M}` is held by at least one eligible member before year `y`'s deaths (either all living ages or adults only, `age >= 10`), and `0` otherwise. Late **availability** is the mean of `C(y)` over `y = 500..999`; **continuity** is the indicator `min_{y=0..999} C(y) = 1`.

---

## Appendix C. Code Architecture, Archive Integrity, and Reproduction

All code, raw world-level CSVs, paired bootstrap contrasts, and SHA-256 manifests live in `github.com/TreyModels/pinnacle-point-models` on branch `explore/ecology-acquisition-theory`.

### C.1 Protocol Provenance (Original Suites vs. Follow-up Archive)
To keep prospective protocols strictly distinct from retrospective controls and exploratory stress tests, the archive separates the runs into two layers (do not sum run counts across layers without deduplication, as several controls share engines and replay original seeds):

- **Original prospective suites (commit d94e0b34):**
  - `publication/theory/three_way_v3/` — 28,800 validation + 4,800 calibration mobile-workshop worlds (`SHA256SUMS` verified; 5/5 unit tests pass).
  - `publication/theory/hidalgo_three_way/` — 27,000 worlds across Tests 1 (4,800), 2 (6,000), 2b (7,200), and 3 (9,000) (`SHA256SUMS` verified; 19/19 unit tests pass).
  - `publication/theory/empirical/` — Paige & Perreault (2024) 64-sequence null analysis (`analyze.py`) and 6 reconstructed Paleolithic craft repertoires (`directed_chains.py`).
- **Follow-up sensitivity & continuity archive (commit 7380c895, publication/theory/followups/, 90 manifest files SHA-256 verified):**
  - `followups/previous/` — 33,750 retrospective control runs (including `n50.csv`, `t1.csv`, `thresholds.csv`, and the 512-subset bow-and-arrow ablation `repertoire.csv`).
  - `followups/bands/` — 22,200 finer band-size runs (`Runs.csv`, `Percentages.csv`).
  - `followups/study/` — 47,920 runs in the latest study (24,320 population sweep in `grid.csv`, 12,000 maintenance/cost runs in `cost_summary.csv`, 3,600 fresh 200-seed comparisons in `check` rows, and 8,000 exploratory refinement/overload follow-ups; 5,000 paired bootstrap resamples with pointwise 95% intervals in `paired.csv`).

### C.2 Verification Commands (Run from Repository Root)
- Verify follow-up archive integrity: `cd publication/theory/followups && sha256sum -c SHA256SUMS`
- Run empirical craft-repertoire unit tests: `python3 -m unittest discover -s publication/theory/empirical -p 'test_*.py' -v`
- Run v3 mobile-workshop unit tests: `python3 -m unittest discover -s publication/theory/three_way_v3 -p 'test_*.py' -v`
- Run three-mechanism suite unit tests: `python3 -m unittest discover -s publication/theory/hidalgo_three_way -p 'test_*.py' -v`
- Replay 24 original follow-up verification cases: `cd publication/theory/followups/study && python3 verify.py`

---

## Appendix D. Supplement: Over-Aspiration Traps and Social-Threshold Freezes

In companion open-ended ratchet runs (`publication/theory/acquisition/`), raising a technology ceiling without budget screening actually *lowered* maintained complexity from `18.88` to `9.93` steps because learners wasted finite budgets on unreachable leaps (**the over-aspiration trap**). Adding a 5-year retry cooldown made unscreened over-aspiration worse (`9.63 → 7.43`), whereas pairing retries with simple budget-feasibility screening lifted maintained complexity from `22.08` to `53.55`. Similarly, requiring a new craft to reach a naive popularity threshold (`25%` or `50%` of adults) before learners copy it froze cumulative innovation at level 1. These dynamics explain why realistic recovery from gaps requires either local scaffolding or feasibility-aware learning rather than blind ambition.

---

## References

- Brown, K. S., Marean, C. W., Herries, A. I. R., Jacobs, Z., Tribolo, C., Braun, D., Roberts, D. L., Meyer, M. C., & Bernatchez, J. (2009). Fire as an engineering tool of early modern humans. *Science*, 325(5942), 859–862.
- Cataldo, D. M., Migliano, A. B., & Vinicius, L. (2018). Speech, stone tool-making and the evolution of language. *PLOS ONE*, 13(1), e0191071.
- Grimm, L. (2000). Apprentice flintknapping: Relating material culture and social practice in the Upper Paleolithic. In J. Sofaer Derevenski (Ed.), *Children and Material Culture* (pp. 53–71). Routledge.
- Hardy, B. L., Moncel, M.-H., Kerfant, C., Lebon, M., Bellot-Gurlet, L., & Mélard, N. (2020). Direct evidence of Neanderthal fibre technology and its cognitive and behavioral implications. *Scientific Reports*, 10, 4889.
- Henrich, J. (2004). Demography and cultural evolution: How adaptive cultural processes can produce maladaptive losses—the Tasmanian case. *American Antiquity*, 69(2), 197–214.
- Henshilwood, C. S., d'Errico, F., van Niekerk, K. L., Coquinot, Y., Jacobs, Z., Lauritzen, S.-E., Menu, M., & García-Moreno, R. (2011). A 100,000-year-old ochre-processing workshop at Blombos Cave, South Africa. *Science*, 334(6053), 219–222.
- Hidalgo, C. A. (2025). *The Infinite Alphabet: How Humans Built a Universe of Information*. PublicAffairs.
- Hidalgo, C. A., & Stojkoski, V. (2025a). Knowledge is non-fungible: How the division of knowledge shapes economic complexity. Working paper (`arXiv:2506.18829`).
- Hidalgo, C. A., & Stojkoski, V. (2025b). Weak-link production and capability traps in economic development. Working paper (`arXiv:2512.10672`).
- Kaplan, H., Hill, K., Lancaster, J., & Hurtado, A. M. (2000). A theory of human life history evolution: Diet, intelligence, and longevity. *Evolutionary Anthropology*, 9(4), 156–185.
- Kremer, M. (1993). The O-ring theory of economic development. *Quarterly Journal of Economics*, 108(3), 551–575.
- Lombard, M., & Haidle, M. N. (2012). Thinking a bow-and-arrow set: Cognitive implications of Middle Stone Age bow and stone-tipped arrow technology. *Cambridge Archaeological Journal*, 22(2), 237–264.
- Marean, C. W. (2014). The origins and significance of coastal resource use in Africa and Western Eurasia. *Journal of Human Evolution*, 77, 17–40.
- Marean, C. W., Bar-Matthews, M., Bernatchez, J., Fisher, E., Goldberg, P., Herries, A. I. R., Jacobs, Z., Jerardino, A., Karkanas, P., Minichillo, T., Nilssen, P. J., Thompson, E., Watts, I., & Williams, H. M. (2007). Early human use of marine resources and pigment in South Africa during the Middle Pleistocene. *Nature*, 449(7164), 905–908.
- Marlowe, F. W. (2005). Hunter-gatherers and human evolution. *Evolutionary Anthropology*, 14(2), 54–67.
- Morgan, T. J. H., Uomini, N. T., Rendell, L. E., Chouinard-Thuly, L., Street, S. E., Lewis, H. M., Cross, C. P., Evans, C., Kearney, R., de la Torre, I., Whiten, A., & Laland, K. N. (2015). Experimental evidence for the co-evolution of hominin tool-making teaching and language. *Nature Communications*, 6, 6029.
- Page, S. E. (2018). *The Model Thinker: What You Need to Know to Make Data Work for You*. Basic Books.
- Paige, J., & Perreault, C. (2024). 3.3 million years of stone tool complexity suggests that cumulative culture began during the Middle Pleistocene. *Proceedings of the National Academy of Sciences*, 121(26), e2319175121.
- Powell, A., Shennan, S., & Thomas, M. G. (2009). Late Pleistocene demography and the appearance of modern human behavior. *Science*, 324(5932), 1298–1301.
- Smith, T. M., Tafforeau, P., Reid, D. J., Pouech, J., Lazzari, V., Zermeno, J. P., Guatelli-Steinberg, D., Olejniczak, A. J., Hoffman, A., Radovčić, J., Makaremi, M., Toussaint, M., Stringer, C., & Hublin, J.-J. (2010). Dental evidence for ontogenetic differences between modern humans and Neanderthals. *Proceedings of the National Academy of Sciences*, 107(49), 20923–20928.
- Wadley, L., Hodgskiss, T., & Grant, M. (2009). Implications for complex cognition from the hafting of tools with compound adhesives in the Middle Stone Age, South Africa. *Proceedings of the National Academy of Sciences*, 106(24), 9590–9594.
- Zollikofer, C. P. E., Beyene, Y., Lordkipanidze, D., & Ponce de León, M. S. (2024). Dental evidence for extended growth in early *Homo* from Dmanisi. *Nature*, 635, 906–911. https://doi.org/10.1038/s41586-024-08205-2
