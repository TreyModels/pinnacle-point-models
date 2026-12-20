# The Ecology of Cumulative Technological Knowledge

*Demography, capability scaffolding, and extended juvenility in cultural transmission*

**Dr. Trey Menefee** | 20 December 2026

---

## Abstract

Why do some human societies sustain elaborate, multi-part technologies across generations while others lose them? Three major frameworks offer competing mechanisms: demographic models tie cultural persistence to group size and social contact; capability-network and material-memory models emphasize reusable stepping-stone skills, local physical workshops, and specialist division of labor; and human life-history models emphasize extended, provisioned juvenility that gives young learners years of protected practice before adult obligations begin. Here, I examine all three mechanisms inside one shared computational framework—spanning over 75,000 simulated worlds across opaque trial-and-error chains, component dependency networks, mobile workshops, output-funded youth support, and specialist teams—and apply the resulting accessibility measure to published Paleolithic operational chains.

Rather than ranking one theory above the others, the simulations identify a conditional division of explanatory labor across regimes. **Scaffolding determines whether a complex craft is learnable at all; extended juvenile practice delivers its greatest leverage near the feasibility threshold; and population size becomes decisive once complex crafts are divided across specialists.** Most strikingly, at a 25-person band scale, **extended juvenility alters which form of social organization is technologically superior**: for a 24-step multi-module technology, coordinated specialists trail generalists without a juvenile window (83.4% vs. 88.1%) but decisively outperform them with a 10-year juvenile window (98.3% vs. 90.9%), whereas tiny bands of 10 suffer weak-link specialist collapse regardless of youth support. In single-head opaque tasks behind a five-step barrier, expanding group size eightfold (25 to 200) leaves steady-state mastery flat and subsidized juvenile practice alone cannot cross the wall (and cancels itself out when youth support crowds out adult teachers). Lowering that barrier by one step through shared stepping-stone crafts lifts persistence from 0% to 100%, opening the threshold zone where extended juvenility adds +19 percentage points in static networks and +13 percentage points in mobile bands with rebuilt workshop clues under strict support costs. Applied to reconstructed Paleolithic operational chains (*chaînes opératoires* and cognigrams), nominal complexity climbs nearly tenfold from Oldowan flakes (2 phases) to Middle Stone Age bow-and-arrow sets (19 phases), while full lithic-plus-organic stepping-stone coding compresses the modeled minimum-bottleneck jump by 84% (19 to 3 phases)—a relative structural compression that disappears if organic crafts such as cordage, woodworking, and compound adhesives are omitted. All main arguments appear in plain prose, with every variable linked to its literature provenance and full code documentation in the Technical Appendix.

**Keywords:** cumulative cultural evolution, demographic models, economic complexity, extended juvenility, epistemic niche construction, material memory, division of labor, Paleolithic archaeology

---

## 1. Introduction: Three Theories of Complex Culture

A hunter who already knows how to twist inner-bark cordage has already solved part of the problem of making a net, a snare, or a bow. A teenager who sits beside a master flintknapper and practices on half-finished cores left around an established hearth faces a vastly smaller guessing problem than an adult trying to reinvent a multi-step weapon from scratch. Finished artifacts can therefore grow dramatically more elaborate over evolutionary time even as the hardest single leap facing each new learner stays small.

Explaining how human groups keep such complex technologies alive is one of the central puzzles of human evolution, especially because the Paleolithic archaeological record preserves composite, multi-part tools—heat-treated silcrete microliths, compound ochre-and-gum adhesives, hafted spears, and early bow-and-arrow sets—that appear, endure for millennia in certain hubs, and vanish elsewhere (McBrearty & Brooks, 2000; Scerri & Will, 2023). Three influential bodies of theory offer distinct answers:

1. **The Demographic World (Headcount and Social Contact).** Following Henrich (2004) and Powell, Shennan, and Thomas (2009), cultural complexity tracks effective population size and connectedness. Bigger groups contain more skilled teachers, produce more lucky innovators, and suffer fewer accidental extinctions when an expert dies. Subsequent critiques showed that demographic effects depend heavily on how tasks are learned and structured (Vaesen et al., 2016; Mesoudi, 2011; André & Baumard, 2020).
2. **The Capability and Material-Memory World (Scaffolding, Relatedness, and Personbytes).** In complexity economics and cognitive ecology—synthesized in César Hidalgo's work on embodied knowledge, non-fungible capabilities, weak-link production, and dynamic capability accumulation (Hidalgo, 2015, 2024, 2025; Hidalgo & Stojkoski, 2025a, 2025b; Macedo et al., 2026) alongside epistemic niche construction (Sterelny, 2010; d'Errico et al., 2026; Haas & Kuhn, 2019)—knowledge is not a single interchangeable quantity that scales linearly with headcount. Complex products require complementary capabilities that fail if any link is missing (an O-ring or weak-link structure). Societies build complexity by climbing *related* stepping-stone skills, anchoring memory in local physical workshops, reinvesting output into new capabilities, and distributing large recipes across teams of specialists (*personbytes*) when a single craft outgrows one human brain.
3. **The Extended-Juvenility World (Provisioned Teenagers).** Human life-history research shows that *Homo sapiens* evolved an unusually long, provisioned juvenile and adolescent stage compared with earlier hominins and Neanderthals, visible directly in fossil tooth enamel growth lines (Bogin, 1999; Kaplan et al., 2000; Dean et al., 2001; Smith et al., 2007, 2010). Giving young people a protected decade of subsidized practice—before they must bear the full subsistence burden of adulthood—reshapes how much trial-and-error learning a society can afford before mortality intervenes.

These three mechanisms are usually modeled in separate literatures with incompatible assumptions. Here, I examine all three inside one unified learning framework—holding individual cognitive capacity fixed—to ask a conditional question: **Under what task structures and resource constraints does demographic scale matter most, when does capability and material scaffolding set the boundary, when does extended juvenility tip survival, and when do all three interact?** The simulations establish conditional mechanisms within explicit, stylized worlds rather than an unconditional empirical ranking of broad real-world theories.

To keep the main text readable across archaeology, anthropology, biology, and complexity science, all arguments and findings below are written in plain English. Every formal symbol, its exact literature anchor and calibration status, all mathematical derivations, and a complete walkthrough of the simulation code and reproducibility checks sit in the Technical Appendix (Appendices A through C).

---

## 2. Rethinking the Learning Problem

Think of learning a traditional craft as working down a checklist of candidate ways to do it. A learner begins with some prior skills, perhaps a few clues from teachers or workshop artifacts, and a habit for choosing what to try next. What decides whether that learner succeeds is not the total number of steps in the finished recipe. It is **how many attempts the learner needs before hitting a working version**, compared with how many attempts they can afford before running out of time, hitting their practice budget, giving up, or dying (Massey, 1994; Arıkan, 1996; Enquist et al., 2016).

Consider a simple three-step task where each step has five possible settings, creating 125 possible combinations in total. If a learner gets feedback only at the very end and has no clues, they must search all 125 combinations, averaging 63 attempts without repeating failed tries. If the learner gets reliable feedback after each individual step, the problem splits into three tiny searches averaging 3 attempts each (9 total) instead of 125.

[FIG:acquisition_concept|Figure 1. The learning problem and its ecological modifications.|Schematic illustration. In the base case, three opaque operations with five settings each create 125 equally likely candidate sequences. Teaching speeds up how many effective tests a novice completes each year without changing the candidate set. Mastering a reusable component or finding an accurate physical workshop trace shrinks the unresolved candidate set from 125 to 25. Repeated movement across camps governs whether a site-bound trace is present when a novice needs it. Formal definitions and literature links appear in Appendices A and B.]

Figure 1 contrasts four ecological levers that modify that baseline search:

- **Teaching** multiplies how many effective tests a novice completes each year (doubling progress in the main benchmarks) while leaving the underlying search space intact. Because teachers are finite, each skilled adult can mentor only a capped number of learners per year.
- **Reusable stepping-stone skills** shrink the search space structurally. Knowing one five-option step in advance cuts the remaining combinations from 125 to 25. Unlike teaching, an already-mastered skill never requires waiting in line for a scarce instructor.
- **Informative physical traces**—half-finished preforms, fixtures, hearths, or waste flakes left at a workshop—narrow the remaining search space in the same structural way, provided the trace is accurate and still present when a novice arrives.
- **Extended juvenility** adds a protected window of subsidized practice years early in life, letting young learners attempt difficult crafts without exhausting their personal adult acquisition budget.

A common shortcut in cultural-evolution modeling is to measure learning difficulty purely by raw step count or by Shannon entropy in bits. Both shortcuts fail once real learning mechanics enter. Two clues carrying the exact same 1 bit or 4 bits of Shannon entropy produce sharply different average search times once probabilities are uneven or clues contain errors (Appendix B.2). Worse, a confident learner following a misleading cue can feel certain while failing completely. In a diagnostic test of 500 paired learners facing a four-step task with one reliable clue (80% accurate) and one strongly misleading clue (5% accurate), flexible Bayesian learners succeeded in 82.4% of trials, learners who ignored clues succeeded in 17.8%, and rigid literal followers succeeded in just 0.8%.

To summarize how hard a uniform, opaque task is for a group, I use a simple shorthand—the **rank-burden index**—measuring the gap between the size of the search space and the maximum effective tests a taught novice can fit inside a practice budget or adult lifetime (Appendix B.3). Inside uniform opaque-chain simulations (80 sealed, held-out configurations across 1 to 12 steps and 2 to 10 settings per step), this single index predicted group persistence with a Brier error of just 0.013 (where 0 is perfect), far outperforming raw step count (0.126), teaching speed alone (0.229), population size alone (0.251), or an additive model of all three (0.074). Yet as we will see in Section 4, this clean one-number predictor breaks down as soon as mobile camps and decaying workshops enter—confirming that individual learning mechanics generalize, while no single universal scaling curve does.

---

## 3. Opaque Walls, Stepping Stones, and Capability Traps

Real technologies rarely sit in isolation. A single craft, such as twisting cordage or preparing an adhesive, feeds into several finished tools. To measure how shared components reshape the learning barrier, imagine mapping every possible combination of skills a learner could hold and drawing a path from knowing nothing to mastering a complex target tool. Along any path, one step is the hardest single leap—requiring the most unmastered operations at once. I call the smallest possible value of that hardest leap, chosen across all valid learning routes, the **minimum-bottleneck barrier** (Appendix B.4).

[FIG:dependency_paths|Figure 2. Equally elaborate products with different accessible routes.|Matched five-step targets (a bow) paired with three auxiliary tools (net, snare, spear), all offering identical 20-day annual rewards and identical nominal step counts. On the left, shared components cut the hardest single leap from five steps down to three (125 combinations instead of 3,125). On the right, separate non-transferable copies leave the bow behind a five-step wall.]

Figure 2 illustrates the core test of Hidalgo's non-fungibility thesis. On the left, a five-step bow shares cord, shaft, and stave skills with three simpler auxiliary tools (a net, a snare, and a spear), cutting the hardest single leap to three steps (125 combinations). On the right, the exact same four tools offer identical nominal step counts and identical rewards, but every tool uses separate, non-transferable parts, leaving the bow behind a five-step wall (3,125 combinations). Across 100 matched held-out worlds with zero direct payoff for standalone parts, the shared network kept the five-step bow alive in **100 of 100 worlds** (93.2% late prevalence), whereas the equal-payoff disjoint network kept it alive in **0 of 100 worlds**. Blocking access to the simpler entry tools wiped out that advantage, and across 40 generated tool networks (12 held out), the minimum-bottleneck barrier predicted survival far better (RMSE 0.166, correlation −0.89) than raw step count (RMSE 0.361) or total overlap (RMSE 0.358). *(A subtle modeling caution also emerged here: letting a component become eligible for a full indivisible annual practice block the moment its reward rises above zero creates a false "economic cliff" at a 0.00001-day reward that vanishes completely under strict budget accounting; see Appendix B.4.)*

### Test 1: Comparing Capability Barriers, Group Size, and Extended Juvenility

In their dynamic theory of economic complexity, Hidalgo and Stojkoski (2025b) predict that as capability requirements intensify, societies cross a threshold from *unconditional convergence* (starting from zero catches up to starting rich) into *conditional convergence* (capability traps where societies starting empty remain stuck at the bottom). To test how this mechanism interacts with demographic scale and extended juvenility under fixed single-head learning budgets, I built a matched family of four 6-step target networks whose exact minimum-bottleneck barriers step cleanly from 2 to 5, and ran 4,800 fresh worlds crossing starting state (0% skilled vs. 100% skilled), band size (25, 50, 100, and 200 people), and a 10-year subsidized juvenile window (both free and slot-costed, holding expected lifespan constant at 45.5 years; full protocol in Appendix C).

[FIG:fig_unified_three_way_traps|Figure 3. Three-mechanism comparison across capability barriers (Test 1; 4,800 worlds).|Panel A shows late-period skilled share across matched 6-step target graphs with minimum-bottleneck barriers from 2 to 5, comparing band size (25 vs. 200), free 10-year youth practice, and slot-costed youth practice. Panel B compares starting from empty (0% skilled) against starting endowed (100% skilled) across all 48 parameter combinations, showing zero initial-state hysteresis.]

Figure 3 delivers three conditional findings:

1. **A sharp structural cliff—but zero starting-state trap under periodic retries.** Across all 48 empty-versus-endowed comparisons, starting from zero and starting from 100% skill converged to the exact same stationary skilled share (mean difference +0.0004, range −0.0045 to +0.0070; Figure 3B). When adults can retry abandoned skills every five years, initial endowment does not lock a band into a separate equilibrium. Instead, the barrier operates as a sharp **structural cliff** in the hardest required leap: survival holds at 100% through barriers of 2 (95–98% skilled), 3 (89–95% skilled), and 4 (58–77% skilled), then drops to **0% persistence** (14–20% skilled) at a barrier of 5.
2. **A conditional single-head ordering: scaffolding sets feasibility, juvenile practice peaks at the threshold, and group size reduces volatility.** Because scaffolding shrinks candidate search space exponentially while teaching and extra practice scale throughput linearly, scaffolding holds a structural advantage in single-head opaque search by construction. The substantive discoveries lie in where that advantage saturates, where juvenile practice adds leverage or backfires, and where the ordering reverses under specialist division of labor (Section 5):
   - **Capability scaffolding (lowering the barrier by one step):** Every single one of 72 contrasts was strongly positive. Dropping the barrier from 5 to 4 added **+43 to +62 percentage points** of skilled adults—shifting the task from unfeasible to persistent.
   - **Demographic scale (scaling band size 8× from 25 to 200):** Stationary skilled share barely moved (−0.7 to +0.3 percentage points) because more heads do not shrink an individual's search space when teachers are already available or the barrier exceeds personal budgets. Larger bands did cut run-to-run volatility roughly threefold, sped initial discovery from empty (from 18.5 years down to 1.6 years at barrier 5), and prevented rare skills from hitting temporary zero.
   - **Extended juvenility (10-year subsidized youth window):** Extra early practice delivered its **largest jump right at the four-step threshold** (**+18.7 percentage points** under free support, lifting skilled share from 58% to 77%), and retained 100% of that gain when youth support cost adult teaching slots because skilled adults were plentiful (youth support consumed only 8.7–9.8% of total slots).
3. **Slot crowding beyond the feasibility threshold.** At a barrier of 5, however, skilled adults are so scarce that charging adult teaching slots to support youths consumed **38.5–51.6% of all teaching capacity**, stealing instruction from learners and **erasing the youth advantage** (0 of 8 slot-costed contrasts remained positive). Under these slot-accounting rules, extended juvenility amplifies crafts near the feasibility boundary rather than conquering opaque barriers alone.

---

## 4. Material Memory, Mobile Workshops, and Surplus-Funded Youth

### The Residence Paradox and Expert-Scarcity Renewal

When helpful physical clues stay anchored at a workshop—heavy anvils, drying racks, firing pits, or half-finished preforms—residential mobility turns learning into a cycle of decay and rebuilding. Under a preservation-only view of the archaeological record, staying at each camp for ten years instead of one year across a 12-site rotation should be catastrophic for site-bound memory, because every camp sits abandoned for 110 years instead of 11.

The simulations show the exact opposite—a **residence paradox**. At a 5% annual decay rate with fast rebuilding (50% per year), stretching stays from one year to ten years wiped out almost all surviving clues on arrival (dropping arrival availability from 0.395 down to 0.002). Yet because living craftspeople had ten full years to rebuild and use the workshop during each stay, average clue availability *during* the visit surged from 0.395 to 0.786, and the share of skilled adults jumped from **47.1% to 96.7%** (and from 5.4% to 96.2% under harsh 25% annual decay).

Two follow-up checks deepen this finding. First, when rebuilding slows down proportionally as experts grow scarce (expert-scarcity renewal, scaling rebuilding probability by the skilled fraction of the band), annual moves collapse even harder—from **45.9% down to just 6.9%** in a 25-person band—while ten-year stays remain rock-solid at **96.4%**. A matched-rate control confirms that this collapse stems from the reduced effective rebuilding rate rather than a separate feedback artifact. Second, moving *people* between mobile bands is not the same as moving *workshops*: in a two-band annual rotation with stationary clues, pooling spare teachers or swapping individuals barely shifted skilled share (46.4% to 46.7% and 46.3%), whereas copying the local material cache jumped prevalence to **94.1%**. Finally, applying the uniform opaque-chain formula directly to mobile bands without refitting caused prediction error to jump more than twelvefold (Brier error rising from 0.013 to 0.166), proving that the timing of visits and rebuilding cannot be collapsed into a single average clue score.

### Mobile Workshops × Extended Juvenility (v3: 28,800 Worlds)

To test how **extended juvenility** interacts with **mobile workshop memory**, I ran a 28,800-world validation grid (50 paired worlds per cell, constant expected lifespan, with independent calibration seeds) comparing a 10-year youth window against two adult counterfactuals: a population-wide adult grant matched to expected youth grants (`C1`) and a targeted unskilled-adult apprenticeship (`C2`), across free, moderate, and strict support regimes (strict support caps supported youths at one per two adults and deducts teaching slots).

[FIG:fig_unified_mobile_reinvestment|Figure 4. Mobile workshop synergy (v3) and endogenous Riccati surplus reinvestment (Test 2b).|Panel A shows late-period skilled share in 25-person mobile bands under strict support costs, contrasting traceless camps, annual moves with fast-renewing traces, and ten-year stays with slow-renewing traces across no-youth, 10-year youth, adult grant C1, and adult apprenticeship C2 arms. Panel B shows the share of youth-years funded endogenously by adult tool surplus across rising youth support costs (Test 2b, starting empty, N=25), illustrating how stepping stones and a 3× target surplus bonus unlock youth funding.]

Figure 4A shows the interaction between mobile workshop traces and extended juvenility under strict provisioning costs:

- **Without workshop traces**, a 10-year youth window gives **no benefit at all** under strict support (18.2% down to 17.7%, paired difference −0.5 percentage points).
- **With fast-renewing workshop traces** during annual moves, the exact same 10-year youth window lifts skilled adults from **73.4% to 86.5%** under strict support (**+13.1 percentage points**, 95% CI +12.8 to +13.5; free-support difference-in-differences interaction **+8.8 percentage points**).
- **At the slow-rebuilding tipping point** (ten-year stays with 5% annual rebuilding), bands without a youth window sit right on the survival knife-edge (**49.9% skilled, 54% persistence**). Adding a 10-year youth window pushes them cleanly across the boundary to **59.5% skilled and 100% persistence** (58.9% and 100% persistence even under strict support).

In every mobile trace cell, subsidized youths outperformed both adult controls (86.7% vs. 74.3% for `C1` and 76.5% for `C2` in the annual fast-trace cell; 100% persistence vs. 62–72% for `C1` and 84% for `C2` at the decadal tipping point). Tracking granted versus *actually used* attempts explains the mechanism: youths used far more of their subsidized practice (59.9 attempts per birth vs. 10.7 for `C1` and 22.1 for `C2`) because front-loading practice reaches learners before mastery or mortality ends eligibility. This contrast reflects a **life-history allocation advantage**, not evidence that an identical number of realized practice attempts works better at age 12 than at age 25.

### Tests 2 & 2b: Endogenous Surplus Reinvestment (Hidalgo's Riccati Loop)

In Hidalgo and Stojkoski's (2025b) dynamic equations, capability growth is funded by reinvesting economic output back into active capabilities. In human societies, feeding and mentoring teenagers requires real adult subsistence surplus. Rather than imposing an arbitrary cap on how many teenagers a band can support, Tests 2 and 2b (13,200 worlds total) tied youth funding directly to **the surplus output produced by the tools adults actually hold**.

Because the two-stage life-history schedule yields roughly 3.8 adults per juvenile, low youth costs (60 surplus units or below; Test 2) almost never bound (only 0.004% of youth-years went unfunded). Once raising a juvenile becomes genuinely expensive (150 to 350 surplus units; Test 2b, up to 32.3% unfunded), output reinvestment couples directly to extended juvenility (Figure 4B):

- **Stepping-stone tools pay the grocery bill for teenagers.** Starting from empty at high youth cost (350 units), bands with shared stepping-stone tools master far more everyday crafts and **fund +27.0 percentage points more youth-years** at $N=25$ (**+29.5 pp** at $N=100$) than bands with disconnected tools, sustaining a **+82.4 percentage-point** gap in complex tool mastery.
- **Riccati feedback concentrates at the four-step cliff.** Tripling the surplus payoff of the complex target (`bonus 3×` vs. `1×`) feeds straight back into youth provisioning: at the intermediate barrier ($b^*=4$, cost 350), it expands funded youth-years by **+25.8 percentage points** ($N=25$) and **+30.7 percentage points** ($N=100$), lifting complex tool mastery by an additional **+5.2 to +5.8 percentage points** (positive Riccati × scaffold interaction of +5.5 pp at $N=25$ and +4.9 pp at $N=100$). Even in this binding regime, empty and endowed bands still converged to the exact same late equilibrium, showing no late-stage bistability.

---

## 5. Personbytes: When All Three Mechanisms Interact (Test 3)

In Tests 1 and 2, demographic scale had almost no effect on steady-state mastery because every individual had to master the entire craft alone. That assumption changes once a technology outgrows a single learner.

Hidalgo's concept of **personbytes** (Hidalgo, 2015, 2025) highlights that complex technologies can exceed what one person can master in a lifetime, leading societies to split them across **teams of specialists**—a weak-link (O-ring) system where the group can produce the technology only if *every* required specialty has at least one living skilled practitioner.

Test 3 (9,000 worlds) placed all three mechanisms into this distributed setting using a 24-step composite technology made of 6 independent modules of 4 opaque steps each (plus 4-module and 3-step comparisons), crossing band size ($N = 10, 25, 50, 100, 200$), organizational architecture (**generalists** learning all 6 modules vs. **random specialists** vs. **scarcity-guided specialists** who pick whichever specialty currently has the fewest living experts), and a 10-year juvenile practice window.

[FIG:fig_unified_personbytes|Figure 5. Personbytes and specialist division of labor (Test 3; 9,000 worlds).|Panel A tracks collective capability (fraction of late years in which all 6 four-step modules are alive) across band sizes from 10 to 200 for generalists, scarcity-guided specialists, and random specialists, with and without a 10-year youth window. Panel B shows the underlying adult mastery rate at large band size, explaining why a 10-year youth window flips the winner at N=25.]

Figure 5 shows how all three mechanisms become jointly consequential once specialization enters:

1. **In tiny bands ($N = 10$), demographic scale sets a hard floor—specialization fails.** With only 10 people covering 6 specialist roles, ordinary mortality and learning delays constantly leave at least one role empty. Coordinated specialists produce the 24-step technology in just **7.9% of years** without youth (21.8% with youth), trailing generalists (**49.2% / 51.0%**). Across all 24 band-size contrasts ($N: 10 \to 200$), the band-size × specialization interaction is strictly positive (up to **+79.8 percentage points**). **Under weak-link division of labor, population size becomes indispensable.**
2. **At a 25-person band scale ($N = 25$), extended juvenility changes which form of social organization is technologically superior.** This crossover is the central organizational result of the paper:

| Architecture ($N = 25$, 6 modules × 4 steps) | Without extended juvenility ($\tau = 0$) | With extended juvenility ($\tau = 10$, free) | With extended juvenility ($\tau = 10$, slot-costed) |
|---|---:|---:|---:|
| **Generalists** (all 6 modules per person) | **88.1%** | 90.9% | 89.2% |
| **Coordinated specialists** (1 module per person) | 83.4% | **98.3%** | **97.4%** |
| **Specialist minus generalist** | −4.6 pp (−8.2 to −1.2) | **+7.4 pp (+5.4 to +9.5)** | **+8.2 pp (+5.8 to +10.6)** |

   Without a juvenile window, even scarcity-guided specialists trail generalists because ordinary adult mastery of a four-step specialty (63%) leaves too many weak-link gaps in a 25-person band. Adding a 10-year juvenile window raises individual specialist mastery from **63% to 90%** (+27 percentage points; Figure 5B), whereas generalists trying to master all six modules climb only from **9% to 13%**. That asymmetry flips the optimal social organization from generalists to coordinated specialists (a specialization × juvenility interaction of **+12.0 percentage points** free and **+12.8 percentage points** slot-costed). Extended juvenility does not merely add marginal skill—it makes division of labor viable inside a small hunter-gatherer band.
3. **In larger bands ($N = 50\text{–}200$), coordinated specialists reach 100% reliability**, whereas generalists at $N=50$ still suffer occasional drop-outs (70–74% strict persistence vs. 100% for specialists).
4. **Coordination matters as much as specialization.** Having young learners choose whichever specialty is currently scarcest beats random specialization by up to **+66.4 percentage points** in small bands (+31.1 pp at $N=25, M=6, k=4, \tau=0$).

---

## 6. Target Selection and the Over-Aspiration Trap

Keeping an existing toolkit alive is not the same as pushing its ceiling higher. In an accumulating model where skilled adults can invent one step beyond the highest known level, novices following a simple ambitious rule—always aim for the highest known level and give up after exhausting their budget—trigger a striking paradox: **raising the ceiling on possible complexity actually lowered the level bands maintained.** Over 20,000-year runs, bands maintained 10.00 steps at a cap of 10 and 18.88 steps at a cap of 20, then collapsed back down to **9.93–10.25 steps** when the cap rose to 40, 80, or 160. One lucky invention lured everyone else into burning their learning budgets on an unreachable target.

Switching novices to a simple **budget-screening rule** (aiming for the highest level predicted to have at least a 50% chance of success given their budget and current workshop traces) completely reversed the collapse, lifting maintained levels at cap 80 from **9.99 to 22.16 steps**.

Two new follow-up tests (1,200 worlds over 5,000 years) close the obvious questions about this trap. First, replacing permanent lifetime lockout with a **five-year retry cooldown** does *not* rescue unscreened over-aspiration—at cap 80, unscreened bands actually dropped slightly further (from 9.63 to 7.43 steps)—whereas pairing the cooldown with budget screening supercharged cumulative growth from **22.08 to 53.55 steps**. Second, naive **popularity-based social targeting** (copying the highest level held by at least 25% or 50% of adults) froze every band at **level 1**: because every new invention begins with a single innovator, strict popularity thresholds block new levels from ever spreading in a 25-person band. Cumulative culture requires learners who screen targets against realistic difficulty rather than blindly chasing either the rarest peak or the strictest majority.

---

## 7. Confronting the Paleolithic Archaeological Record

### 7.1 Why Presence-Absence Lists Cannot Identify Scaffolding (Paige & Perreault, 2024)

How does the minimum-bottleneck barrier behave on real archaeological data? First, I applied the exact solver to the published sequence-level procedural-unit dataset of Paige and Perreault (2024): 64 archaeological stone-tool sequences (plus 10 primate/experimental baselines) scored as present or absent across 32 procedural units from 3.27 million to 10,100 years ago, across 24 sensitivity settings and 500 runs of three randomized null models.

In the global empty-start model, average raw procedural-unit count more than doubles after 600,000 years ago (from 4.57 to 10.44 units), while the average minimum-bottleneck barrier stays flat at **2.10 units**. At first glance, that looks like dramatic proof of stepping-stone scaffolding. Closer inspection exposes **floor compression**: because the smallest sequence in the dataset (Lomekwi 3) has 2 units, 2 is the mathematical floor, and 46 of 50 post-600,000-year sequences sit directly on that floor. Randomized nulls match the exact same drop (fixed-margin shuffle mean 2.05, $p = 0.930$; count-matched date shuffle 2.11, $p = 0.505$). Regional pools show sharp jumps (up to 10.43 in the Americas and 7.10 in Oceania) purely because late Holocene colonization and 100,000-year sampling gaps reset local pools to empty. The negative result is sharp and instructive: **unordered lithic presence-absence matrices erase step order and organic components, making them structurally unable to distinguish deliberate stepping-stone scaffolding from basic unit frequency.**

### 7.2 Directed Paleolithic Operational Chains and the Hidden Role of Organic Crafts

To test how the minimum-bottleneck measure behaves once prerequisite order and organic components are restored, I applied the exact solver (verified identically by monotone fixed-point search and exhaustive Dijkstra search) to **directed operational graphs** reconstructed from published Paleolithic *chaînes opératoires* and cognigrams—where each phase represents an indivisible operational sub-goal (Haidle, 2010; Lombard & Haidle, 2012): **Oldowan flakes** (~2.6 Ma), **Schöningen wooden throwing spears** (~300 ka; Haidle, 2010), **Pinnacle Point PP5–6 heat-treated silcrete microliths** (~71 ka; Brown et al., 2009, 2012), **Sibudu compound adhesives** (~70 ka; Wadley et al., 2009; Wadley, 2010), **MSA hafted stone-tipped spears** (~70 ka; Lombard, 2005; Wadley et al., 2009), and **MSA bow-and-arrow sets** (~64 ka; Lombard & Haidle, 2012). Importantly, these reconstructed chains and assigned stepping-stone crafts are **interpretive structural inputs** drawn from published archaeological syntheses; they do not directly measure the search spaces faced by prehistoric learners, but they allow us to test what the model implies under explicit coding assumptions.

[FIG:fig_unified_paleolithic_chains|Figure 6. Modeled minimum-bottleneck barriers on reconstructed Paleolithic operational chains.|Panel A compares nominal operational phases (no scaffolding), lithic-plus-fire scaffolding only, and full lithic-plus-organic scaffolding (including documented intermediate crafts such as ochre kits, woodworking, 3-ply cordage, and standalone adhesives). Panel B shows robustness across 1,000 random phase-weight draws (Uniform{1, 2, 3}), confirming that the modeled reduction is structural rather than an artifact of unit weighting.]

Figure 6 illustrates three structural implications of these reconstructed chains:

- **Nominal complexity climbs nearly tenfold—while modeled scaffolded difficulty stays flat.** From an Oldowan flake (2 phases) to a Middle Stone Age bow-and-arrow set (19 phases), nominal phase count increases 9.5×. Under full lithic-plus-organic stepping-stone coding, however, the hardest required single leap stays at **2 to 3 phases**—an **84.2% reduction** for the bow-and-arrow set (from 19 down to 3). Under the model's uniform five-option branching assumption ($V=5$), that barrier drop corresponds mathematically to an **11.2-order-of-magnitude** smaller candidate space (a model-derived combinatorial implication, not an empirically measured prehistoric search count).
- **Organic crafts are the structural bridge in these reconstructions.** Look at the middle bars in Figure 6A: if only stone-working and fire stepping stones are coded (`lithic_fire_only`), the hafted MSA spear remains at a barrier of **10** and the bow-and-arrow set at **14**. Including documented organic intermediate crafts—ochre pigment kits (Pinnacle Point 164 ka, Blombos 100 ka), wooden spears/shafts (Schöningen 300 ka), 3-ply fibre cordage (Abri du Maras; Hardy et al., 2020), and standalone compound adhesives (Sibudu 70 ka)—is what lowers the modeled barrier from 14 down to 3.
- **Robust to unequal phase weights—while keeping archaeological phases distinct from simulated dimensions.** Giving double weight to indivisible multi-variable thermal, chemical, and mechanical phases yields nominal burdens of 7 (PP5–6 microlith) and 25 (MSA bow-and-arrow), which fall under full scaffolding to **5** (80% reduction). Across 1,000 random phase-weight draws (Uniform{1, 2, 3}; Figure 6B), the bow-and-arrow median barrier drops from **38.0 to 6.0** (90% interval 5.0–8.0). An archaeological operational phase, however, has no independently established equivalence to a simulated five-option search dimension ($V=5$). The empirical comparison therefore demonstrates **relative structural compression**—how strongly shared organic crafts decouple bottleneck burden from total phase count—rather than a direct numerical calibration onto the simulated $b^* = 3\text{–}5$ threshold.

### 7.3 Converging Fossil and Excavation Anchors

Four independent lines of paleoanthropological and archaeological evidence anchor this three-way phase space in the Pleistocene record:

1. **Dental Histology and Extended Juvenility.** Tooth enamel growth increments (perikymata and molar eruption timing) from Jebel Irhoud (~300 ka; Smith et al., 2007; Hublin et al., 2017) and comparative Neanderthal versus early *Homo sapiens* samples (Dean et al., 2001; Smith et al., 2010) establish that prolonged childhood and delayed adolescence emerged specifically in *Homo sapiens*, while Neanderthals matured faster. Our models explain why this life-history shift did not trigger an instant, uniform technological explosion: extended juvenility fails against opaque walls alone (Test 1) and unlocks major gains only where stepping stones, rebuilt workshops, or band-scale specialist teams are in place.
2. **Novice Knapping Floors in Persistent Base Camps.** Refitted Paleolithic living floors directly preserve child and adolescent flintknappers practicing beside masters—most famously at Étiolles (Pigeot, 1990), Solvières (Grimm, 2000), and Mesolithic-Neolithic sites (Högberg, 2008). At Étiolles, masters knapped at the hearth center while novices sat on the periphery reworking **exhausted cores and half-finished preforms left behind by masters**—an archaeological pattern consistent with the modeled interaction between material scaffolding and juvenile practice.
3. **The "Flickering" Middle Stone Age Record.** Coastal and rock-shelter hubs such as Pinnacle Point PP5–6 (71 ka, enduring ~11,000 years; Brown et al., 2012), Sibudu (Wadley et al., 2009), and Still Bay/Howiesons Poort assemblages appear and vanish in ways that pure demographic booms struggle to explain alone (Vaesen et al., 2016; Scerri & Will, 2023). Our residence paradox, scarcity-renewal test (6.9% at 1-year stays vs. 96.4% at 10-year stays), and Riccati surplus model show how a modest 25-person band can keep complex crafts near 96–98% reliability when rich coastal patches allow multi-year stays and fund teenage apprentices—and lose them rapidly when sea-level shifts (Wren et al., 2020) force higher mobility, even without a regional demographic crash.
4. **The Band-Size Floor for Composite Specialization.** Early Paleolithic stone assemblages reflect generalist production, whereas late MSA and Upper Paleolithic assemblages combine multi-material composite weapons, specialized craft loci, and evidence of larger aggregated social networks (Migliano et al., 2020; Sikora et al., 2017). Test 3 provides a quantitative explanation: specialist personbytes collapse in tiny 10-person bands (8% vs. 49% for generalists), and at 25-person band scale they require *both* scarcity-guided coordination and extended juvenility to beat generalists (98% vs. 91%).

| Mechanism | Primary Empirical Proxy | Rival Explanation | Key Falsification Check |
|---|---|---|---|
| **Shared stepping-stone paths (Capability scaffolding)** | Linked disappearance of tools sharing a bottleneck component; drop in novice first-success time when reusable sub-skills are taught first | Indiscriminate demographic loss; raw step count | Requires directed *chaînes opératoires* + organic preservation controls, not unordered lithic counts |
| **Informative traces & cue quality** | Novice reuse of half-finished preforms vs. visually similar irrelevant debitage; wider gap between rigid and flexible learners as cue reliability drops | Opportunistic raw-material scavenging; general site familiarity | Compare procedurally informative intermediates against matched irrelevant waste |
| **Within-stay rebuilding vs. decay** | Rising workshop fixture/clue density across multi-year stays despite long abandonment gaps | Preservation-only arrival survival | Control for time-averaged palimpsests and unmeasured background camps; hold total occupied time fixed |
| **Workshop × youth synergy (Scaffolding × Juvenility)** | Apprentice knapping signatures (high error rates on reused master cores) concentrated in long-stay base camps rather than ephemeral camps | Uniform age-independent expedient knapping | Compare novice refit ratios across independently dated stay durations |
| **Surplus-funded juvenility (Output reinvestment)** | Dietary/dental indicators of provisioned adolescents co-occurring with dense auxiliary toolkits | Exogenous ecological abundance alone | Separate subsistence richness from auxiliary toolkit breadth |
| **Personbyte band-size floor (All three mechanisms)** | Spatially segregated craft workshops and asymmetric occupational wear emerging only above ~25-person aggregation thresholds and modern dental maturation | Generalist seasonal task switching | Pair bioarchaeological specialization proxies with settlement/aggregation size and life-history proxies |

---

## 8. Discussion: Conditional Complementarity Across Regimes

Bringing all six modeling modules and both archaeological analyses together reframes the debate among demographic, capability-network, and life-history accounts of cumulative culture. Rather than establishing one mechanism as universally dominant, the models show **conditional complementarity**: scaffolding determines whether a task is learnable within finite budgets, extended juvenile practice adds the most leverage near the feasibility threshold, and population size becomes decisive once complex crafts are divided across specialists. Most importantly, **the $N=25$ specialization crossover shows that life history and social organization co-determine technological viability**: extended juvenility does not merely accelerate individual learning—it changes whether a 25-person band is better served by generalists or by a coordinated division of labor.

| Modeled Regime | Primary Binding Lever(s) | Conditional Quantitative Signature in Models |
|---|---|---|
| **Tiny bands ($N \approx 10$)** | **Demographic floor** (generalists outperform specialists) | O-ring specialist chains drop to 8% vs. 49% for generalists; headcount sets the minimum viable scale for division of labor. |
| **Single-head opaque barrier ($b^* \ge 5$)** | **Capability scaffolding** | Scaling $N$ 8× (25→200) stays flat at 14–20%; paid youth slots crowd out adult teachers (39–52% of slots); dropping $b^*$ from 5→4 lifts prevalence by +43–62 pp. |
| **Threshold zone ($b^* = 4$) & mobile camps** | **Scaffolding × Extended juvenility** | Youth window delivers peak gain (+19 pp at $b^*=4$; +13 pp strict in mobile camps; 54%→100% persistence at slow-renewal tipping point) and is endogenously funded by stepping-stone surplus (+27–31 pp). |
| **25-person band ($N = 25$) + 24-step multi-module tech** | **Demography + Personbytes + Extended juvenility** | Band size ($N=25$) keeps specialist roles viable, modular specialization splits the 24-step burden, and extended juvenility flips coordinated specialists from trailing (83% vs. 88%) to outperforming generalists (98% vs. 91%). |

### Limitations of the Models

Six boundaries govern how these results should be interpreted:

1. **Outcome-informed status of v3.** The mobile-juvenility v3 protocol was frozen before its 28,800 validation seeds ran, but was designed after inspecting v1/v2 diagnostics (where permanent lifetime abandonment blocked adult retries). By contrast, Tests 1, 2, 3, and the directed Paleolithic chain solver were prospectively frozen on fresh disjoint seeds before execution; Test 2b was explicitly labeled as a post-hoc binding-cost follow-up.
2. **Life-history allocation vs. equal-used practice.** Youth's victory over adult controls (`C1`, `C2`) reflects higher realized use before mastery or mortality, not a biological claim that identical practice attempts are intrinsically more effective in adolescent brains.
3. **Stylized costs and accurate traces.** Teaching slots and surplus units are abstract modeling proxies, not measured Pleistocene kilocalories; mobile workshop traces are assumed accurate and cost-free to rebuild (with the explicit Bayesian reliability diagnostic tested separately in single-generation trials).
4. **No primary invention or genetic evolution.** Most population runs test cultural maintenance, reacquisition, or convergence to defined tool graphs under fixed individual cognition; none models open-ended invention or genetic selection on brain size or life history.
5. **Structural vs. historical archaeological coding.** The directed Paleolithic *chaîne opératoire* graphs test structural accessibility under published operational sequences, not direct measurements of ancient learning trials or confirmed historical transmission paths.
6. **No universal scalar law.** The rank-burden index works cleanly inside uniform opaque chains (Brier 0.013) but degrades when transferred to mobile workshops (0.166). The causal building blocks hold across architectures; a single summary formula does not.

---

## References

Ambrose, S. H. (2010). Coevolution of composite-tool technology, constructive memory, and language. *Current Anthropology*, 51(S1), S135–S147. https://doi.org/10.1086/650296

André, J.-B., & Baumard, N. (2020). Cultural evolution by capital accumulation. *Evolutionary Human Sciences*, 2, Article e18. https://doi.org/10.1017/ehs.2020.19

Arıkan, E. (1996). An inequality on guessing and its application to sequential decoding. *IEEE Transactions on Information Theory*, 42(1), 99–105. https://doi.org/10.1109/18.481781

Bogin, B. (1999). Evolutionary perspective on human growth. *Annual Review of Anthropology*, 28, 109–153. https://doi.org/10.1146/annurev.anthro.28.1.109

Bridges, A. D., Royka, A., Wilson, T., Lockwood, C., Richter, J., Juusola, M., & Chittka, L. (2024). Bumblebees socially learn behaviour too complex to innovate alone. *Nature*, 627(8004), 572–578. https://doi.org/10.1038/s41586-024-07126-4

Brown, K. S., Marean, C. W., Herries, A. I. R., Jacobs, Z., Tribolo, C., Braun, D., Roberts, D. L., Meyer, M. C., & Bernatchez, J. (2009). Fire as an engineering tool of early modern humans. *Science*, 325(5942), 859–862. https://doi.org/10.1126/science.1175028

Brown, K. S., Marean, C. W., Jacobs, Z., Schoville, B. J., Oestmo, S., Fisher, E. C., Bernatchez, J., Karkanas, P., & Matthews, T. (2012). An early and enduring advanced technology originating 71,000 years ago in South Africa. *Nature*, 491(7425), 590–593. https://doi.org/10.1038/nature11660

Cataldo, D. M., Migliano, A. B., & Vinicius, L. (2018). Speech, stone tool-making and the evolution of language. *PLOS ONE*, 13(1), Article e0191071. https://doi.org/10.1371/journal.pone.0191071

Dean, C., Leakey, M. G., Reid, D., Schrenk, F., Schwartz, G. T., Stringer, C., & Walker, A. (2001). Growth processes in teeth distinguish modern humans from *Homo erectus* and earlier hominins. *Nature*, 414(6864), 628–631. https://doi.org/10.1038/414628a

Derex, M., Bonnefon, J.-F., Boyd, R., & Mesoudi, A. (2019). Causal understanding is not necessary for the improvement of culturally evolving technology. *Nature Human Behaviour*, 3(5), 446–452. https://doi.org/10.1038/s41562-019-0567-9

d'Errico, F., Meneganzin, A., & Colagè, I. (2026). Scaffolding minds: Human collective intelligence through space, body and material symbols. *Philosophical Transactions of the Royal Society B: Biological Sciences*, 381(1948), Article 20240448. https://doi.org/10.1098/rstb.2024.0448

Enquist, M., Ghirlanda, S., & Eriksson, K. (2011). Modelling the evolution and diversity of cumulative culture. *Philosophical Transactions of the Royal Society B: Biological Sciences*, 366(1563), 412–423. https://doi.org/10.1098/rstb.2010.0132

Enquist, M., Lind, J., & Ghirlanda, S. (2016). The power of associative learning and the ontogeny of optimal behaviour. *Royal Society Open Science*, 3(11), Article 160734. https://doi.org/10.1098/rsos.160734

Fang, G. (2026). Which cultural complexity needs cumulative explanation? *Biology & Philosophy*, 41(3), Article 23. https://doi.org/10.1007/s10539-026-10024-w

Fogarty, L., & Creanza, N. (2017). The niche construction of cultural complexity: Interactions between innovations, population size and the environment. *Philosophical Transactions of the Royal Society B: Biological Sciences*, 372(1735), Article 20160428. https://doi.org/10.1098/rstb.2016.0428

Grimm, L. (2000). Apprentice flintknapping: Relating material culture and social practice in the Upper Palaeolithic. In J. Sofaer Derevenski (Ed.), *Children and Material Culture* (pp. 53–71). Routledge.

Haas, R., & Kuhn, S. L. (2019). Forager mobility in constructed environments. *Current Anthropology*, 60(4), 499–535. https://doi.org/10.1086/704710

Haidle, M. N. (2010). Working-memory capacity and the evolution of modern cognitive potential: Implications from animal and early human tool use. *Current Anthropology*, 51(S1), S149–S166. https://doi.org/10.1086/650295

Hardy, B. L., Moncel, M.-H., Kerfant, C., Lebon, M., Bellot-Gurlet, L., & Mélard, N. (2020). Direct evidence of Neanderthal fibre technology and its cognitive and behavioral implications. *Scientific Reports*, 10(1), Article 4889. https://doi.org/10.1038/s41598-020-61839-w

Henrich, J. (2004). Demography and cultural evolution: How adaptive cultural processes can produce maladaptive losses: The Tasmanian case. *American Antiquity*, 69(2), 197–214. https://doi.org/10.2307/4128416

Hidalgo, C. A. (2015). *Why Information Grows: The Evolution of Order, from Atoms to Economies*. Basic Books.

Hidalgo, C. A. (2024). Knowledge is non-fungible. In P. Chen, W. Elsner, & A. Pyka (Eds.), *Routledge International Handbook of Complexity Economics*. Routledge. https://arxiv.org/abs/2210.02561

Hidalgo, C. A. (2025). *The Infinite Alphabet: And the Laws of Knowledge*. Allen Lane / Penguin Random House.

Hidalgo, C. A., & Stojkoski, V. (2025a). The theory of economic complexity. *arXiv preprint* arXiv:2506.18829. https://arxiv.org/abs/2506.18829

Hidalgo, C. A., & Stojkoski, V. (2025b). Capability accumulation and conditional convergence: Towards a dynamic theory of economic complexity. *arXiv preprint* arXiv:2512.10672. https://arxiv.org/abs/2512.10672

Högberg, A. (2008). Playing with flint: Tracing a child's imitation of adult work in a lithic assemblage. *Journal of Archaeological Method and Theory*, 15(1), 112–131. https://doi.org/10.1007/s10816-007-9050-4

Hublin, J.-J., Ben-Ncer, A., Bailey, S. E., Freidline, S. E., Neubauer, S., Skinner, M. M., Bergmann, I., Le Cabec, A., Benazzi, S., Harvati, K., & Gunz, P. (2017). New fossils from Jebel Irhoud, Morocco and the pan-African origin of *Homo sapiens*. *Nature*, 546(7657), 289–292. https://doi.org/10.1038/nature22336

Kaplan, H., Hill, K., Lancaster, J., & Hurtado, A. M. (2000). A theory of human life history evolution: Diet, intelligence, and longevity. *Evolutionary Anthropology*, 9(4), 156–185.

Kobayashi, Y., Wakano, J. Y., & Ohtsuki, H. (2019). Evolution of cumulative culture for niche construction. *Journal of Theoretical Biology*, 472, 67–76. https://doi.org/10.1016/j.jtbi.2019.04.013

Kolodny, O., Creanza, N., & Feldman, M. W. (2015). Evolution in leaps: The punctuated accumulation and loss of cultural innovations. *Proceedings of the National Academy of Sciences*, 112(49), E6762–E6769. https://doi.org/10.1073/pnas.1520492112

Kolodny, O., Creanza, N., & Feldman, M. W. (2016). Game-changing innovations: How culture can change the parameters of its own evolution and induce abrupt cultural shifts. *PLOS Computational Biology*, 12(12), Article e1005302. https://doi.org/10.1371/journal.pcbi.1005302

Lombard, M. (2005). Evidence of hunting and hafting during the Middle Stone Age at Sibidu Cave, KwaZulu-Natal, South Africa: A multianalytical approach. *Journal of Human Evolution*, 48(3), 279–300. https://doi.org/10.1016/j.jhevol.2004.11.006

Lombard, M., & Haidle, M. N. (2012). Thinking a bow-and-arrow set: Cognitive implications of Middle Stone Age bow and stone-tipped arrow technology. *Cambridge Archaeological Journal*, 22(2), 237–264. https://doi.org/10.1017/S095977431200025X

Lucas, A. J., Kings, M., Whittle, D., Davey, E., Happé, F., Caldwell, C. A., & Thornton, A. (2020). The value of teaching increases with tool complexity in cumulative cultural evolution. *Proceedings of the Royal Society B: Biological Sciences*, 287(1939), Article 20201885. https://doi.org/10.1098/rspb.2020.1885

Macedo, M., Oyarzun, M., Candia, C., & Hidalgo, C. A. (2026). Cultural proximity reveals a local premium in collective memory. *PNAS Nexus*, 5.

Marean, C. W., Bar-Matthews, M., Bernatchez, J., Fisher, E., Goldberg, P., Herries, A. I. R., Jacobs, Z., Jerardino, A., Karkanas, P., Minichillo, T., Nilssen, P. J., Thompson, E., Watts, I., & Williams, H. M. (2007). Early human use of marine resources and pigment in South Africa during the Middle Pleistocene. *Nature*, 449(7164), 905–908. https://doi.org/10.1038/nature06204

Massey, J. L. (1994). Guessing and entropy. *Proceedings of the 1994 IEEE International Symposium on Information Theory*, 204.

McBrearty, S., & Brooks, A. S. (2000). The revolution that wasn't: A new interpretation of the origin of modern human behavior. *Journal of Human Evolution*, 39(5), 453–563. https://doi.org/10.1006/jhev.2000.0435

Mesoudi, A. (2011). Variable cultural acquisition costs constrain cumulative cultural evolution. *PLOS ONE*, 6(3), Article e18239. https://doi.org/10.1371/journal.pone.0018239

Mesoudi, A., & Thornton, A. (2018). What is cumulative cultural evolution? *Proceedings of the Royal Society B: Biological Sciences*, 285(1880), Article 20180712. https://doi.org/10.1098/rspb.2018.0712

Migliano, A. B., Battiston, F., Viguier, S., Page, A. E., Dyble, M., Schlaepfer, R., Smith, D., Astete, L., Ngales, M., Gomez-Gardenes, J., Latora, V., & Vinicius, L. (2020). Hunter-gatherer multilevel sociality accelerates cumulative cultural evolution. *Science Advances*, 6(9), Article eaax5913. https://doi.org/10.1126/sciadv.aax5913

Morgan, T. J. H., Uomini, N. T., Rendell, L. E., Chouinard-Thuly, L., Street, S. E., Lewis, H. M., Cross, C. P., Evans, C., Kearney, R., de la Torre, I., Whiten, A., & Laland, K. N. (2015). Experimental evidence for the co-evolution of hominin tool-making teaching and language. *Nature Communications*, 6(1), Article 6029. https://doi.org/10.1038/ncomms7029

Paige, J., & Perreault, C. (2024). 3.3 million years of stone tool complexity suggests that cumulative culture began during the Middle Pleistocene. *Proceedings of the National Academy of Sciences*, 121(26), Article e2319175121. https://doi.org/10.1073/pnas.2319175121

Perreault, C. (2011). The impact of site sample size on the reconstruction of culture histories. *American Antiquity*, 76(3), 547–572. https://doi.org/10.7183/0002-7316.76.3.547

Pigeot, N. (1990). Technical and social actors: Flintknapping specialists and apprentices at Magdalenian Étiolles. *Archaeological Review from Cambridge*, 9(1), 126–141.

Powell, A., Shennan, S., & Thomas, M. G. (2009). Late Pleistocene demography and the appearance of modern human behavior. *Science*, 324(5932), 1298–1301. https://doi.org/10.1126/science.1170165

Risko, E. F., & Gilbert, S. J. (2016). Cognitive offloading. *Trends in Cognitive Sciences*, 20(9), 676–688. https://doi.org/10.1016/j.tics.2016.07.002

Scerri, E. M. L., & Will, M. (2023). The revolution that still isn't: The origins of behavioral complexity in *Homo sapiens*. *Journal of Human Evolution*, 179, Article 103358. https://doi.org/10.1016/j.jhevol.2023.103358

Sikora, M., Seguin-Orlando, A., Sousa, V. C., Albrechtsen, A., Korneliussen, T., Ko, A., Rasmussen, S., Dupanloup, I., Nigst, P. R., Bosch, M. D., Renaud, G., Allentoft, M. E., Margaryan, A., Vasilyev, S. V., Veselovskaya, E. V., Borutskaya, S. B., Deviese, T., Comeskey, D., Higham, T., ... Willerslev, E. (2017). Ancient genomes show social and reproductive behavior of early Upper Paleolithic foragers. *Science*, 358(6363), 659–662. https://doi.org/10.1126/science.aao1807

Smith, T. M., Tafforeau, P., Reid, D. J., Grün, R., Eggins, S., Boutakiout, M., & Hublin, J.-J. (2007). Earliest evidence of modern human life history in North African early *Homo sapiens*. *Proceedings of the National Academy of Sciences*, 104(15), 6128–6133. https://doi.org/10.1073/pnas.0700747104

Smith, T. M., Tafforeau, P., Reid, D. J., Pouech, J., Lazzari, V., Zermeno, J. P., Guatelli-Steinberg, D., Olejniczak, A. J., Hoffman, A., Radovčić, J., Makaremi, M., Toussaint, M., Stringer, C., & Hublin, J.-J. (2010). Dental evidence for ontogenetic differences between modern humans and Neanderthals. *Proceedings of the National Academy of Sciences*, 107(49), 20923–20928. https://doi.org/10.1073/pnas.1010906107

Sterelny, K. (2010). Minds: Extended or scaffolded? *Phenomenology and the Cognitive Sciences*, 9(4), 465–481. https://doi.org/10.1007/s11097-010-9174-y

Stojkoski, V., & Hidalgo, C. A. (2026). Optimizing economic complexity. *Research Policy*, 55. https://arxiv.org/abs/2503.04476

Vaesen, K., Collard, M., Cosgrove, R., & Roebroeks, W. (2016). Population size does not explain past changes in cultural complexity. *Proceedings of the National Academy of Sciences*, 113(16), E2241–E2247. https://doi.org/10.1073/pnas.1520288113

van Leeuwen, E. J. C., DeTroy, S. E., Haun, D. B. M., & Call, J. (2024). Chimpanzees use social information to acquire a skill they fail to innovate. *Nature Human Behaviour*, 8(5), 891–902. https://doi.org/10.1038/s41562-024-01836-5

Wadley, L. (2010). Compound-adhesive manufacture as a behavioral proxy for complex cognition in the Middle Stone Age. *Current Anthropology*, 51(S1), S111–S119. https://doi.org/10.1086/649836

Wadley, L., Hodgskiss, T., & Grant, M. (2009). Implications for complex cognition from the hafting of tools with compound adhesives in the Middle Stone Age, South Africa. *Proceedings of the National Academy of Sciences*, 106(24), 9590–9594. https://doi.org/10.1073/pnas.0900957106

Wilks, C. E. H., Rafetseder, E., Renner, E., Atkinson, M., & Caldwell, C. A. (2021). Cognitive prerequisites for cumulative culture are context-dependent: Children's potential for ratcheting depends on cue longevity. *Journal of Experimental Child Psychology*, 204, Article 105031. https://doi.org/10.1016/j.jecp.2020.105031

Wren, C. D., Botha, S., De Vynck, J., Janssen, M. A., Hill, K., Shook, E., Harris, J. A., Wood, B. M., Venter, J., Cowling, R., Franklin, J., Fisher, E. C., & Marean, C. W. (2020). The foraging potential of the Holocene Cape south coast of South Africa without the Palaeo-Agulhas Plain. *Quaternary Science Reviews*, 235, Article 105789. https://doi.org/10.1016/j.quascirev.2019.06.012

Yaman, A., Tian, S., & Lindström, B. (2026). Semantic knowledge guides innovation and drives cultural evolution. *Proceedings of the National Academy of Sciences*, 123(22), Article e2530750123. https://doi.org/10.1073/pnas.2530750123

---

# Technical Appendix

This appendix provides (A) a complete variable-to-literature grounding table tying every symbol and parameter to its scholarly provenance and calibration status, (B) all formal mathematical equations and derivations, and (C) a plain-English walkthrough of the simulation codebase, event loops, unit tests, and exact SHA-256 reproducibility commands.

## Appendix A. Complete Variable-to-Literature Grounding Table

Every variable used across the six simulation modules and the empirical analyses is listed below. **Calibration status** distinguishes *structural/theoretical* parameters (derived from formal theory), *ethnographic/paleoanthropological* anchors (motivated by empirical scales), and *stylized/hypothetical* comparative-statics sweeps (explicitly not claimed as measured Pleistocene constants).

| Symbol | Module(s) | Default / Sweep | Plain-English Meaning | Literature Anchor & Calibration Status |
|---|---|---|---|---|
| `N` (`N_pop`) | All population modules | 10, 25, 50, 100, 200 | Band or local group size | **Ethnographic anchor:** Classic mobile forager residential band (~25 adults/individuals) up to regional aggregation scales (Henrich, 2004; Powell et al., 2009; Migliano et al., 2020). |
| `V` | Opaque, Components, Residence, Tests 1–3 | 5 (swept 2–10 in opaque) | Candidate settings per opaque step | **Theoretical:** Branching factor of discrete sequential search / associative chains (Enquist et al., 2016; Massey, 1994; Arıkan, 1996). Stylized comparative-statics parameter. |
| `k`, `k_mod` | Opaque, Residence, Test 3 | 1–12 (core 5); Test 3: 3, 4 | Unresolved opaque steps per task or module | **Archaeological/Theoretical:** Multi-step production chains and cognigram phases (Paige & Perreault, 2024; Haidle, 2010; Wadley et al., 2009). |
| `S = V^k` | All learning modules | $5^2 = 25$ to $5^6 = 15,625$ | Nominal candidate search space | **Theoretical:** Exact combinatorial search size under terminal-only feedback (Enquist et al., 2016; Massey, 1994). |
| `R_pi`, `F_pi(n)` | Ordered guessing | Exact discrete CDF | Rank of first working try; success probability within `n` tries | **Theoretical:** Ordered guessing moments and finite-budget acquisition distributions (Massey, 1994; Arıkan, 1996). |
| `A` | All population modules | 12 attempts/year | Baseline annual physical practice attempts | **Stylized:** Fixed annual learning throughput holding individual cognition constant across worlds (Mesoudi, 2011; André & Baumard, 2020). |
| `m` | All population modules | 2× (swept 1–1,000×) | Teaching speed multiplier | **Experimental anchor:** Experimental stone-flaking studies show instruction speeds acquisition relative to reverse engineering/imitation (Morgan et al., 2015; Cataldo et al., 2018; Lucas et al., 2020). Exact multiplier is stylized. |
| `cap` (`kappa`) | Components, v3, Tests 1–3 | 3 slots/skilled adult/year | Shared annual teaching and youth-support capacity per skilled adult | **Ethnographic/Stylized:** Finite mentor bandwidth per skilled adult; prevents infinite free teaching (Henrich, 2004; Migliano et al., 2020). Unit is abstract slot, not measured hours. |
| `c_att`, `f` | Opaque, Components, Tests 1–3 | `0.1 * k * (1 + f)` days (`f = 1`) | Time/failure cost per practice attempt | **Theoretical:** Acquisition cost scaling with task length and failure waste (Mesoudi, 2011; André & Baumard, 2020). Stylized. |
| `W`, `Y`, `B_j` | Components, Tests 1–3 | `W = 5`, `Y = 20`, `B_j = 100` days | Opportunity-cost learning budget before abandonment | **Theoretical:** Capital-accumulation stopping rule where learners abandon a craft once spending exceeds a multiple of annual payoff (André & Baumard, 2020). Stylized. |
| `D` | Opaque, Residence transfer | $\log_2(S) - \log_2(A m \min(H_{\text{blk}}, L))$ | Operational rank-burden index | **Theoretical:** Log-scale gap between search space and lifetime/budget effective tries (derived in Appendix B.3 from Massey, 1994). |
| `b*` | Components, Test 1, Test 2, Empirical | Exact graph minimax (2–19) | Minimum-bottleneck barrier (hardest required leap along best path) | **Theoretical/Complexity:** Micro-learning formalization of Hidalgo's relatedness / adjacent capabilities (Hidalgo, 2015, 2025; Hidalgo & Stojkoski, 2025a) and Enquist et al. (2011) / Kolodny et al. (2015) dependencies. |
| `q_j`, `q_a`, `L` | v3, Tests 1–3 | `q_j = exp(-1/90)`, `L = 45.50` yrs | Juvenile and adult annual survival; constant expected learning lifespan | **Life-history anchor:** Two-stage survival separating lower juvenile/adolescent hazard from adult hazard while holding expected lifetime constant to isolate timing from longevity (Kaplan et al., 2000; Bogin, 1999). Exact hazards are hypothetical. |
| `tau` | v3, Tests 1–3 | 0, 5, 10, 15 years | Length of subsidized juvenile/adolescent practice window | **Fossil/Life-history anchor:** Prolonged human childhood and adolescence documented in *Homo sapiens* dental enamel histology vs. faster-maturing Neanderthals (Bogin, 1999; Dean et al., 2001; Smith et al., 2007, 2010). |
| `retry` | v3, Tests 1–3, Target/Social | 5-year cooldown | Years before an adult may retry an abandoned target (fresh episode) | **Stylized:** Lifelong-learning approximation allowing re-entry after temporary failure without permanent lockout (contrasted directly against permanent lockout in Section 6). |
| `eta`, `z`, `s_tr` | Bayesian Cue, Residence, v3 | `eta` 0.05–1.0; `s_tr` 0, 0.5, 0.8 | Trace reliability, subset size, scalar trace-strength exponent | **Cognitive/Archaeological anchor:** Epistemic niche construction, cognitive offloading, and cue longevity (Sterelny, 2010; Risko & Gilbert, 2016; Wilks et al., 2021; d'Errico et al., 2026). Scalar exponent `s_tr` is a stylized shortcut. |
| `delta`, `rho` | Residence, Scarcity, v3 | `delta` 0.05, 0.25; `rho` 0.05, 0.5 | Annual unprotected trace decay and per-visit rebuilding rate | **Archaeological/Complexity anchor:** Taphonomic decay vs. persistent-place reuse (Haas & Kuhn, 2019; Marean et al., 2007) and Hidalgo's Law 1 (accumulation vs. forgetting; Hidalgo, 2025; Macedo et al., 2026). Stylized rates. |
| `dwell`, `sites` | Residence, v3 | `dwell` 1–80 yrs; 12 sites or 2-place | Residential stay length and camp itinerary | **Ethnographic/Archaeological anchor:** Forager residential mobility cycles and coastal vs. inland stay duration (Haas & Kuhn, 2019; Wren et al., 2020; Brown et al., 2012). |
| `c_youth`, `bonus` | Tests 2 & 2b | `c_youth` 0–350; `bonus` 1×, 3× | Endogenous surplus cost per supported youth-year; target output multiplier | **Complexity/Life-history anchor:** Endogenous output reinvestment parameter $\gamma$ from Hidalgo & Stojkoski's (2025b) Riccati capability dynamics coupled to adult provisioning of juveniles (Kaplan et al., 2000). Stylized units. |
| `M`, `arch` | Test 3 | `M` in {4, 6}; generalist vs. specialist | Independent modules in a composite tech; generalist vs. personbyte specialist | **Complexity/Archaeological anchor:** Hidalgo's *personbytes* and weak-link O-ring production (Hidalgo, 2015, 2025; Hidalgo & Stojkoski, 2025a) and Lombard & Haidle's (2012) symbiotic multi-component systems. |
| `d_u` | Empirical Section 7.2 | Uniform 1; cognigram {1,2}; MC {1,2,3} | Phase difficulty weight in directed Paleolithic *chaînes opératoires* | **Archaeological anchor:** Indivisible cognigram operational phases (Haidle, 2010; Wadley, 2010; Brown et al., 2009, 2012; Lombard & Haidle, 2012; Hardy et al., 2020). |

---

## Appendix B. Formal Mathematical Equations and Derivations

### B.1 Ordered Guessing and Lifetime Acquisition

Let a task have candidate set $\Omega$, true working configuration $X$, learner information $I$, and search policy $\pi$. Let $R_\pi(X, I)$ be the rank of the first working try, with finite-test acquisition CDF $F_\pi(n \mid I) = \Pr(R_\pi \le n \mid I)$. Under uniform terminal-feedback search over $k$ unresolved operations with $V$ settings each, $S = V^k$, $F(n) = \min(1, \lfloor n \rfloor / S)$, and $\mathbb{E}[R] = (S + 1)/2$.

With annual survival $\sigma$, annual attempts $A$, teaching multiplier $m$, and $H_{\text{blk}}$ permitted annual search blocks before budget abandonment, exact lifetime acquisition probability under constant teaching is:

$$P_{\text{acq}} = \sum_{t=1}^{H_{\text{blk}}} \sigma^{t-1} \big[F(Amt) - F(Am(t-1))\big] \qquad \text{(B1)}$$

### B.2 Non-Fungibility of Entropy vs. Search Rank

Shannon entropy $H(X \mid I = i)$ does not uniquely determine expected search rank once candidate probabilities are nonuniform. For example, $p = (0.5, 0.5, 0)$ and $w = (\theta, (1-\theta)/2, (1-\theta)/2)$ with $\theta \approx 0.773$ both carry exactly 1 bit of Shannon entropy, yet their optimal expected ranks are 1.50 versus 1.34. Under calibrated beliefs ($\mu = p$), testing candidates in decreasing order of true posterior probability minimizes expected rank and maximizes every finite-budget acquisition probability.

### B.3 Operational Rank-Burden Index and Teacher-Scarcity Closure

The operational rank-burden index used in Section 2 is $D = \log_2(S) - \log_2[A m \min(H_{\text{blk}}, L)]$, where $L$ is characteristic adult lifetime. Mean-field teacher scarcity solves the coupled fixed-point system for competent fraction $\varphi$ and active unskilled fraction $\psi$ with taught share $x_{\text{teach}} = \min(1, \kappa \sigma \varphi / \psi)$.

### B.4 Minimum-Bottleneck Barrier

Let $M$ be a learner's mastered skill set and let product $j$ require component set $R_j$ with phase weights $d_u$ and extra assembly burden $e_j$. The unresolved burden of learning $j$ from state $M$ is $\Delta(j, M) = e_j + \sum_{u \in R_j \setminus M} d_u$. Over all valid entry paths $\Gamma$ from the starting state to the target, the minimum-bottleneck barrier is:

$$b^* = \min_{\Gamma} \max_{j \in \Gamma} \Delta(j, M_j) \qquad \text{(B2)}$$

Because $\Delta(j, M)$ is monotone non-increasing in $M$, $b^*$ is computed exactly in polynomial time by binary-searching a monotone fixed-point closure and cross-verified against exhaustive Dijkstra search over mastery states.

### B.5 Periodic Residence Recurrence

For a binary site trace with unprotected annual decay $\delta$, absent-to-present transition $\alpha = \gamma_{\text{new}}[1 - \delta(1 - q_0)]$, present-to-present transition $\gamma = 1 - \delta(1 - q_1)$, persistence slope $\beta = \gamma - \alpha$, stay length $\tau_{\text{occ}}$, absence length $\tau_{\text{abs}}$, $\Lambda = \beta^{\tau_{\text{occ}}}$, $\xi = \alpha \sum_{i=0}^{\tau_{\text{occ}}-1} \beta^i$, and absence survival $Q = (1-\delta)^{\tau_{\text{abs}}}$, stationary arrival and mean occupied-year trace probabilities are:

$$v_{\text{arr}}^* = \frac{Q \xi}{1 - Q \Lambda}, \qquad v_{\text{occ}}^* = \frac{1}{\tau_{\text{occ}}} \sum_{t=0}^{\tau_{\text{occ}}-1} \left[\alpha \sum_{i=0}^{t-1} \beta^i + \beta^t v_{\text{arr}}^*\right] \qquad \text{(B3–B4)}$$

### B.6 Two-Stage Constant-Lifespan Survival and Matched Adult Grants

With juvenile window $\tau$ and juvenile annual survival $q_j = \exp(-1/90)$, expected learning-before-death periods are $L(\tau, q_j, q_a) = \sum_{a=0}^{\tau-1} q_j^a + q_j^\tau / (1 - q_a)$. Holding $L$ fixed at $L(0, q_j, \exp(-1/45)) = 45.50185$ solves uniquely for adult survival:

$$q_a(\tau) = 1 - \frac{q_j^\tau}{L - \sum_{a=0}^{\tau-1} q_j^a} \qquad \text{(B5)}$$

For population-wide adult control `C1`, the finite-horizon annual grant is calibrated on independent seeds over interior births ($100 \le \text{birth} \le T - 200$) as total granted youth attempts divided by total realized adult-years.

### B.7 Hidalgo–Stojkoski Weak-Link & Endogenous Reinvestment Coupling

In Hidalgo and Stojkoski (2025a, 2025b), weak-link output $Y_{cp} \propto \prod_b (1 - q_{pb}(1 - r_{cb}))$ and output reinvestment rate $\gamma$ produce the Riccati capability dynamics $dr_{cb}/dt = -\gamma\langle q\rangle r_{cb}^2 + (\gamma(2\langle q\rangle - 1) - \delta\langle q\rangle)r_{cb} + \gamma(1-\langle q\rangle)$. In Tests 2 and 2b, band surplus $S_{\text{band}}(y) = \sum_{i \in \text{adults}} \sum_{j \in \text{prod}} \mathbf{1}[i \text{ holds } j] \, y_j$ (with $y_{\text{target}} = 20 \cdot \text{bonus}$) directly funds up to:

$$n_{\text{funded}}(y) = \left\lfloor \frac{S_{\text{band}}(y)}{c_{\text{youth}}} \right\rfloor \qquad \text{(B6)}$$

supported youths per year. In Test 3 (Personbytes), collective weak-link capability in year $y$ for an $M$-module technology is:

$$Y_{\text{band}}(y) = \prod_{m=1}^{M} \mathbf{1}\!\left[\text{holders}_m(y) \ge 1\right] \qquad \text{(B7)}$$

for specialists, compared against $\mathbf{1}[\exists i : \sum_m \mathbf{1}[i \text{ holds } m] = M]$ for single-head generalists.

---

## Appendix C. Code Architecture, Event Loops, and Reproducibility Walkthrough

All simulation code, unit tests, raw world outputs, and SHA-256 manifests live in the public repository `TreyModels/pinnacle-point-models` on branch `explore/ecology-acquisition-theory` under `publication/theory/`. All heavy simulation loops are compiled to native machine code via `numba.njit(cache=True)` and executed deterministically with fixed per-world seeds and independent death/search streams.

### C.1 Directory Map and Module Walkthrough

- **`acquisition/`** — Uniform opaque-chain simulations, exact Equation B1 checks across 2.1M isolated learner trials, held-out Brier scoring, and partial-feedback experiments.
- **`components/model.py`** — Core agent-based component-network engine (`graph()`, `choose()`, `run_core()`). Tracks per-agent bitmasks for held skills (`held[i]`) and abandoned items (`gone[i]`), exact per-item budget accounting, and exact solver verification (`graph_metrics()`).
- **`residence/model.py` + `scarcity_experiment.py`, `matched_rate_experiment.py`, `target_social_experiment.py`** — Mobile 12-site and 2-place workshop simulation. Each year: (1) check site traces, (2) allocate teachers and advance learning, (3) rebuild missing traces (skill-gated, automatic, or fraction-scaled `rho * holders/N`), (4) apply use-protected decay $\delta$, (5) advance mortality and camp rotation. Also houses the accumulating ceiling/aspiration model with permanent lockout vs. 5-year cooldown and social-threshold targeting.
- **`three_way_v3/` (`components_v3.py`, `residence_v3.py`, `design.py`, `run.py`, `analyze.py`, `test_v3.py`)** — The 28,800-world mobile and component juvenility suite. Enforces strict per-adult slot conservation (`debit + used_teaching + remaining == capacity`, max 3 slots per skilled adult) every year via runtime assertions, 5-year fresh-episode retry cooldowns, and separate `legacy` $\tau=0$ parity checks against the unmodified baseline models.
- **`hidalgo_three_way/` (`test1_traps.py`, `test2_reinvestment.py`, `test2b_binding.py`, `test3_personbytes.py` + unit tests `test_*.py`)** — The 27,000-world prospective Hidalgo × Henrich × Trey suite:
  - `test1_traps.py`: Builds matched 6-step target graphs with exact $b^* \in \{2, 3, 4, 5\}$ (verified by both exhaustive DFS and Dijkstra), crosses `empty` vs. `endowed`, $N \in \{25, 50, 100, 200\}$, and $\tau \in \{0, 10\}$ (free & moderate).
  - `test2_reinvestment.py` & `test2b_binding.py`: Replaces exogenous youth caps with endogenous annual surplus accounting `supported <= floor(band_surplus / c_youth)` across unbinding (`0–60`) and binding (`150–350`) youth costs and `bonus` $\in \{1, 3\}$.
  - `test3_personbytes.py`: Implements $M \in \{4, 6\}$ independent modules of $k_{\text{mod}} \in \{3, 4\}$ opaque steps across `generalist`, `specialist_random`, and `specialist_needed` (scarcity-guided birth assignment with uniform random tie-breaking), enforcing a strict 1-module cap on specialists and the exact O-ring weak-link collective output rule.
- **`empirical/` (`analyze.py`, `directed_chains.py`, `test_directed_chains.py`)** — Exact monotone fixed-point and exhaustive Dijkstra $b^*$ solvers applied to (a) Paige & Perreault's (2024) 64-sequence CSV with 500 Curveball and temporal null shuffles, and (b) the 6 directed Paleolithic *chaînes opératoires* / cognigrams across 3 scaffolding regimes and 1,000 random phase-weight draws.
- **`figures/make_unified_figures.py`** — Regenerates Figures 3–6 at 300 DPI directly from the verified CSV summaries with zero manual editing.

### C.2 Exact Reproduction Commands and Verification Checksums

From the repository root (`publication/theory/` parent):

```bash
# 1. Verify all 19 unit tests for Tests 1-3 + 3 unit tests for directed Paleolithic chains
python3 -m unittest discover -s publication/theory/hidalgo_three_way -p 'test_*.py' -v
python3 -m unittest publication/theory/empirical/test_directed_chains.py -v
python3 -m unittest discover -s publication/theory/three_way_v3 -p 'test_*.py' -v

# 2. Reproduce Hidalgo x Henrich x Trey Tests 1, 2, 2b, 3 (27,000 worlds) and directed chains
python3 publication/theory/hidalgo_three_way/test1_traps.py --workers 4
python3 publication/theory/hidalgo_three_way/test2_reinvestment.py --workers 4
python3 publication/theory/hidalgo_three_way/test2b_binding.py --workers 4
python3 publication/theory/hidalgo_three_way/test3_personbytes.py --workers 4
python3 publication/theory/empirical/directed_chains.py

# 3. Verify SHA-256 checksums on raw world archives
cd publication/theory/results/hidalgo_three_way_v1 && shasum -a 256 -c SHA256SUMS
cd ../three_way_juvenility_v3 && shasum -a 256 -c SHA256SUMS
```

**Recorded SHA-256 Checksums (`results/hidalgo_three_way_v1/SHA256SUMS`):**
- `test1_worlds.csv` (4,800 worlds): `f49601b2b184a491b00930bc1692d1fda6125d70e46f4a7bb5761fcbfe4a0d1d`
- `test2_worlds.csv` (6,000 worlds): `45c802b096e9be78ec53cd0ee5783d00c45e1702e93910619da7cad384c85338`
- `test2b_worlds.csv` (7,200 worlds): `931d5b5b928f3f4f3427a3715d8ae570a3d75a12d941aefd33ad5dc88b86402f`
- `test3_worlds.csv` (9,000 worlds): `56fe22df9570cd0198a471e40b3dd6432e7e4f494ee396d8561e1cf605a82775`
