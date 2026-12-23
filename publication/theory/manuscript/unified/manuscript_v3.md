# The Ecology of Cumulative Technological Knowledge

A Many-Model Approach to Learning, Specialization, and Cultural Continuity

Dr. Trey Menefee Working Paper · 23 December 2026 Code & verified archives: github.com/TreyModels/pinnacle-point-models (explore/ecology-acquisition-theory)

## Abstract

How does a small community preserve a technology if no one knows the entire recipe? I follow simulated bands in which the death of the last person who knows how to make one component can interrupt production. Among 200 bands of 40 people assigned to six specialties, the tool could be made in 98.7% of the final 500 years on average. Only 40% could do so every year over that same period. Across the full 1,000 years, supported early practice raised continuity from 15% to 87%. In a separate experiment I offered the same number of additional attempts each year for ten years. When the offer began at birth, 89% of bands retained the ability to produce the tool throughout the run, compared with 20% when it began at age ten. Learners in both groups learned at the same rate per attempt. Allowing specialists to reconsider which craft to learn helped even when each could master only one. A second craft could insure the band against loss or leave its members with too little time to maintain either skill. I use reconstructed Paleolithic repertoires to examine how much of the apparent difficulty of learning a craft depends on what a learner can carry over from other work.

## 1. Introduction

Consider a child in a Pleistocene community learning to make a bow and arrows. She might already know how to twist plant fiber into cordage for nets and snares, scrape a straight wooden shaft and tend a fire to prepare a resin and ochre adhesive. Each craft could be useful in its own right. What appears to us to be an extraordinary leap might, to the child, be a series of modest advances on what she already knows.

A different question arises if our unit of analysis is a foraging band. The band could make a tool in nearly every year and yet lose the ability to make it at least once over its existence. As members can relearn the missing skills, keeping a tradition and recovering it after an interruption are different problems.

Suppose one person in a band knows how to prepare a compound adhesive. A larger band may increase the chance that somebody learns the recipe before that expert dies. Providing for a young apprentice's practice could help earlier if the band can make use of her work. A second proficient maker provides some insurance against sudden loss, but keeping two demanding crafts current takes time. Under what conditions are adding people, providing early practice and training backups substitutes for one another, and under what conditions do they encounter the same constraints?

Three research traditions address how small societies acquire and retain complex technologies. Demographic models concern the size and connectedness of populations (Henrich, 2004; Powell et al., 2009). Work on capability networks and economic complexity considers intermediate skills transferable to other crafts, material traces at workshops, and the distribution of knowledge across specialists ("personbytes", Hidalgo, 2025; Hidalgo & Stojkoski, 2025a, 2025b). Life-history models emphasize the unusually long, adult-provisioned period of learning in humans (Kaplan et al., 2000; Smith et al., 2010). As these traditions tend to have their own stylized models they seldom examine the mechanisms on the same computational grounds.

Following Page (2018), I use several models because the question changes with the scale of analysis. Population growth can increase the probability that somebody in a band discovers a technique without greatly increasing each person's probability of mastery. If production depends on complementary specialists, the same increase in population can prevent interruptions. Disagreement among models thus helps establish which assumptions matter to each outcome.

## 2. Learning Mechanics, Thresholds, and Outcomes

## 2.1 How an opaque recipe is learned

Imagine a craft such as heat-treating silcrete, preparing a compound ochre adhesive or making a hafted weapon, in which every hidden step has V = 5 possible settings and only one of them works. If a learner is trying to discover three hidden steps together and does not know which step was at fault when an attempt fails, the learner must search a space of 5^3 = 125 combinations (63 attempts on average). Suppose the three steps can each be learned through a craft with a use of its own, and that the skills learned in these crafts can be reused. The learner needs to search at most 5 + 5 + 5 = 15 combinations, and the mean is now 9 attempts instead of 63 (at most 15 instead of 125).

The learnability of a craft depends in part on its minimum-bottleneck jump (b∗), the largest number of hidden steps still to be learned together along the easiest path through the existing crafts. The nominal length of a recipe can thus greatly exceed the hardest step in acquiring it.

In the individual-learning baseline, each agent has A = 12 attempts per model year and a finite acquisition budget (budget = 100, at 0.1 per step per attempt, plus the cost of repeating the original effort after a failure, f = 1). Upon exhausting the budget there is a 5-year cooldown. Teaching from a skilled adult multiplies progress (m = 2, informed by experimental flaking benchmarks of roughly 2.0x–3.3x, Morgan et al., 2015; Cataldo et al., 2018), subject to the adult's cap of three slots (cap = 3). Figure 1 gives four ways in which conditions at a camp alter the search problem: teaching, reusable crafts, informative workshop traces and persistent sites where traces renew. Ten years of supported early practice (tau = 10) vary the learning opportunity over the life cycle.

![Figure](figures_v3/image1.png)

Figure 1. The baseline opaque-recipe learning problem and the four ecological levers that reshape it at the camp level: teaching (m), reusable stepping-stone skills (lowering b∗), informative physical traces left at workshops, and persistent places where traces renew rather than decay. Extended early practice (tau) acts across the life cycle by adding supported juvenile attempts while holding expected lifespan constant.

## 2.2 Outcome glossary

Because the models concern different senses in which a skill can persist, the results specify whose skills are counted, over what period and whether young learners can contribute to production.

Prevalence (all ages vs. adult prevalence): The proportion of living members of the group who hold the skill, averaged across the final 500 model years (y = 500–999). In the original experiments adult prevalence counts people aged at least tau. Under tau = 10 this means age 10 or older, while under tau = 0 all living ages count as adult. Early skill acquisition changes the composition of the group being counted.

Availability: The proportion of the final 500 model years in which the group could produce the whole technology, with each of the specialties held by at least one member before the deaths in that year. The group may subsequently recover skills following gaps.

Continuity. I count the bands in which somebody holds each required skill at every annual observation and divide by the number of histories. Unless otherwise specified I use all 1,000 observations. I also make the comparison over the last 500 years alone. A skill lost after one observation and recovered before the next escapes this measure.

Majority criterion: Mean late prevalence of at least 50%. The persist flag in the original single-head trap experiment (Test 1) required both continuity and attainment of that majority criterion. Reporting the two separately allows us to see cases where the craft survives among a minority.

Rossetti (n.d., Section 3.2.2) notes that “The data within a replication may or may not be independent.” I distinguish observations within each finite-horizon history from observations across independently generated histories. I first calculate the outcome for each simulated band and use the separate histories for estimates of continuity and uncertainty. The paired bootstrap resamples matched seeds, and the Wilson intervals describe Monte Carlo variation at individual settings. Neither includes uncertainty about the prehistoric values of model inputs.

For a proportion near one half, 200 independent histories give a Monte Carlo standard error of about 3.5 percentage points, compared with 5 points for 100 histories and 7.9 for 40. These figures give an indication of the precision available in the different experiments. I report pointwise intervals throughout. Particularly striking comparisons selected after inspecting several results warrant a further test on fresh histories.

## 3. Capability Cliffs, Population Scale, and Mentor Crowding

Crafts seldom develop in isolation. In the first of two networks in Figure 2, making a net, a snare, a spear of matched complexity or a bow involves several of the same skills (preparing cordage, shafts or adhesives). In the disjoint network, there are separate skills for the bow even where the component is the same as one in another craft. Thus bows of the same nominal complexity in the two networks can require quite different jumps in learning.

![Figure](figures_v3/image2.png)

Figure 2. Left: a shared capability network in which everyday crafts (net, snare, matched-complexity spear) lower the hardest single jump (b∗) required to reach the target bow. Right: a disjoint network in which the target bow shares no transferable parts with the auxiliary crafts, leaving the learner facing a steep opaque cliff.

In a prospective grid of 4,800 worlds (Test 1), I varied bottleneck height (b∗ in {2, 3, 4, 5}), group size (N in {25, 50, 100, 200}) and initial skill endowment (empty or endowed) under three schedules. The first has tau = 0, the second has 10 years of support (tau = 10 free), and the third has 10 years of support charged to adult teaching time (tau = 10 moderate, each youth costs one of a skilled adult's three slots). Expected total learning lifetime is held at 45.5 model years (q_a(10) = 0.9751 vs. q_0 = 0.9780). Each supported learner gets bonus = 12 physical attempts a year in addition to the baseline A = 12 charged to the budget (24 attempts per year, Appendix B.6).

![Figure](figures_v3/image3.png)

Figure 3. Single-head capability traps and three-mechanism comparison (Test 1, 4,800 worlds). Panel A: mean late all-age prevalence across bottleneck heights b∗ = 2 to 5 under no extra practice, free early support, and slot-costed early support. Panel B: empty vs. endowed starting states converge to similar late-period means across all 48 paired cells (+0.04 pp mean difference).

The three contrasts concern how difficult the new skill is to acquire, how frequently somebody in the band knows it, and how much teaching time is available for supported practice.

A sharp change in mastery between b∗ = 4 and b∗ = 5. Reducing the largest jump from b∗ = 5 to b∗ = 4 raises late all-age prevalence by +43.1 to +61.6 percentage points (adult prevalence by +43.1 to +70.8 pp). Across 48 comparisons, the empty and endowed groups converge to similar late means (+0.04 percentage points, range −0.45 to +0.70 pp). Retrying after 5 years and unassisted adult discovery (3.2% per episode even at b∗ = 5) allow recovery from zero skilled holders. In the endowed b∗ = 5 baseline of 200 people, 100% of histories have at least one skilled holder throughout 1,000 years, but 0% meet the majority criterion. Across all b∗ = 5 conditions, 98.17% attain 10% late prevalence and only 1.50% attain 25%.

Group size and rare skills. Late-period prevalence changes little if population increases from N = 25 to N = 200 (−0.71 to +0.26 pp). Learners still face a search space of 5^(b∗) and mentor capacity scales linearly with N. The discrete search model omits the continuous skill variance and copying of the best model through extreme values in Henrich (2004). At b∗ = 5, the mean time to first discovery falls from 18.5 years (N = 25) to 1.6 (N = 200). The share of endowed worlds that never drop to zero skilled holders rises from 18–58% at N = 25 to 100% at N = 200.

Mentor time determines the benefits of early practice. At b∗ = 4 with N = 25, empty start and free support, an extra ten years of practice raises all-age prevalence from 57.77% to 76.49% (+18.72 pp), and adult prevalence from 57.77% to 88.20% (+30.43 pp). At b∗ = 4 there are many skilled mentors, so support costs only 9.7–10.1% of adult teaching slots and the gain persists in slot-costed support. At b∗ = 5 only about 15% hold the necessary skill. Supporting youths consumes 34.1–51.6% of teaching slots and correspondingly less teaching is available, offsetting the benefit of additional early practice (0 out of 8 slot-costed contrasts statistically positive, with all 95% CIs spanning zero).

## 4. Residence, Workshop Traces, and Endogenous Surplus

What adults do with a particular recipe leaves a material record at a site. Cores, scatters of debitage, hearths, broken shafts and ochre-processing kits could provide clues to somebody attempting the craft at a later date. How useful such material would be might depend on how people move between sites and on the opportunities younger learners have to practice.

Two comparisons can be made from the 28,800 validation worlds (and 4,800 calibration worlds). One concerns the usefulness of traces at frequently visited or more continuously occupied places, and the other concerns how support for early practice interacts with their renewal. The adult-grant controls help to interpret the second comparison.

Traces on arrival and traces during occupation. Given ten-year stays (high tethered site fidelity rather than uninterrupted sedentism), the probability that an old trace survives until the band's return falls from 0.395 under annual moves to 0.002 under 10-year stays. While people occupy a site, however, fast-renewing traces almost double occupied-year clue availability (0.395 → 0.786), and mastery rises from 47.1% to 96.7%. If the rate of renewal depends on the proportion of skilled adults, mastery among bands moving annually falls (45.9% → 6.9%) while it stays at 96.4% under 10-year site fidelity.

Mobile workshops and early practice reinforce each other. With annual moves and fast-renewing traces (rho = 0.5), ten years of practice supported under strict costs raise all-age prevalence from 73.4% to 86.5% (+13.1 pp, with adult prevalence rising from 73.4% to 95.1% and a free-support interaction of +8.84 pp). Where traces renew slowly during decadal stays, all-age prevalence without support is 49.9% (54% strict continuity). With early practice the prevalence reaches 59.5% under free support and 58.9% under strict support (adult prevalence of 68.2% and 67.7% respectively), and continuity reaches 100%.

Grants offered and attempts used. With annual moves, fast-renewing traces and free support, bands with youth support reach 86.7% all-age prevalence, compared with 74.3% for a population-wide adult grant (C1) and 76.5% for unskilled-adult apprenticeships (C2). The grants per birth for C1 and youths are nearly identical (114.16 vs. 114.18), but youths use 59.94 extra attempts, compared with 10.70 for C1 and 22.06 for C2. Many adults already know the craft or die before spending the grants.

Two qualifications concern the implementation of these controls. Under slot-costed C1 the mentor slots are debited in youth years and grants paid to adults. In the archived C2 code, apprentice_eligible() did not exclude adults in the 5-year cooldown, wasting 34–42% of apprenticeship years. Patching the check (a 50-seed sensitivity test) raises C2 continuity with decadal stays and slow traces from 84% to 92–94% (Youth remains at 100%). With tau = 10, changing annual practice speed also changes the age of adult participation and mortality by age while keeping expected lifespan constant. The comparison neither identifies a biological advantage to early learning nor explains the evolution of longer childhood.

![Figure](figures_v3/image4.png)

Figure 4. Mobile workshop traces and endogenous surplus financing. Panel A: all-age prevalence under annual moves with and without informative traces (v3 validation, 28,800 worlds). Panel B: funded youth-years in the endogenous-surplus follow-up (Test 2b, 7,200 worlds) as per-youth food cost rises from 0 to 350 surplus units across disjoint (b∗ = 5), intermediate (b∗ = 4), and shared (b∗ = 3) networks.

## 4.1 Stepping-stone crafts finance early practice

What if adults have to feed learners from the surplus their crafts produce? Hidalgo and Stojkoski's (2025b) work on the reinvestment of surplus motivates this mechanism, without formal equivalence to their Riccati equations. In 7,200 worlds in Test 2b, youth support is constrained by food surplus instead of mentor slots (zero-cost baseline, Appendix B.5). At <= 60 units per youth (Test 2) just 0.004% of youth-years go unfunded across all runs (0.006% among paid cells). At 150–350 units the constraints bind (32.3% unfunded overall at cost 350 and 62.1% in 25-person disjoint bands, Figure 4B). At b∗ = 3, shared crafts fund +27.0 pp (N = 25) to +29.5 pp (N = 100) more youth-years than disjoint crafts. With b∗ = 4 and cost 350, a 3× target-tool surplus bonus increases funded youth-years by +25.8 pp (N = 25) and +30.7 pp (N = 100), and mastery by +5.2 to +5.8 pp. The positive bonus × scaffold interaction is +4.4 pp for N = 25 (largest at +5.5 pp at cost 250) and +4.9 pp for N = 100.

## 5. Specialization, Continuity, and the Cost of a Backup

A tailored hide garment, a composite harpoon or a bow-and-arrow set depends on several complementary specialties. If the band loses just one of them it cannot produce the whole tool. This is the weak-link or O-ring problem described by Kremer (1993) and Hidalgo and Stojkoski (2025a).

## 5.1 Who decides which craft a child will learn?

Suppose the band has only one person who knows how to prepare the adhesive. I can assign a newborn child to that craft. By the time she is in a position to learn it, two other people may have succeeded in making the adhesive and the last bowstring maker may have died. In both the assigned and flexible arrangements I assume that the band knows how many people hold each skill. What differs is when the learner can act on that information.

In an initial development experiment with 50 seeds (Test 3, 9,000 worlds, six four-step modules), the assigned specialists pool their individual modules while solo generalists must each master all six. For 10-person bands of specialists the late availability is only 7.9%, against 49.2% for solo generalists. At N = 25, ten years of support reverse the ranking: among specialists, from 83.4% to 98.3% (97.4% slot-costed), and among solo generalists, from 88.1% → 90.9% (89.2% slot-costed). The respective increases in individual mastery are from 63% to 90% for specialists and 9% to 13% for solo learners mastering all six. At N = 50, uninterrupted continuity without support is 76% for specialists and 62% for solo generalists, rising with support to 100% and 70–74%, respectively.

The generalists in this first experiment could not pool what they knew. I therefore repeated the comparison with teams in which different people could supply different parts of the tool. One team learns the crafts in a fixed sequence. In another, each learner chooses a scarce skill whenever she starts a new learning episode. Assigned specialists keep the craft allocated to them at birth. In the follow-up all groups start with every craft represented and support draws on adult teaching time. I used 200 fresh histories per condition for the comparisons in Figure 5.

If learners can form teams and there are 25 people, assigned specialists can produce the tool in 82.69% of late years in the absence of extra practice, compared with 87.97% for teams learning in a fixed sequence (−5.28 pp). When early practice is paid for in teaching time, availability rises to 97.31% and 91.44%, respectively (+5.87 pp for assigned specialists). This is a shift of +11.15 percentage points in their relative advantage (paired bootstrap 95% interval 9.05 to 13.27). If only adults can participate in making the tool, however, the supported difference becomes −0.12 points (−1.37 to 1.12). With flexible allocation of learning toward the skills that are scarce in the group, coverage of all specialties is 100% of observed late years under both practice schedules.

Both supported arms in the adult-only comparison use tau = 10. Across the practice schedules, however, the definition of adult eligibility changes along with practice and age-specific survival. The intervention therefore does not isolate the effect of juvenile practice alone.

At 40 people with assigned specialties, late availability rises from 98.74% to 99.95% with supported early practice. There is an appreciably larger difference in the number of groups that never lose a specialty over the course of the simulation. Across the 1,000 years, continuity rises from 15% to 87% (difference +72 percentage points, 95% interval 65 to 78.5). If only adults can make the tool, the supported continuity proportion falls to 30%. The required skills are counted before the deaths in each year, and once lost, may be regained through relearning.

![Figure](figures_v3/image5.png)

Figure 5. Teams pooling their skills. Panel A compares late availability in bands of 25. Panel B gives the proportion of bands of 40 with all six specialties represented at every annual observation for 1,000 years (200 histories per condition, 95% Wilson intervals). Under the original adult rule everybody qualifies without support and only people aged ten or older qualify with support.

How much of the difference between 98.7% availability and 15% continuity in Figure 5 arises from observing the bands for twice as long when measuring continuity? Restricting both measures to the last 500 years, I found that 40% of the unsupported bands could make the tool every year. Of the 200 bands, 111 could make it in at least 95% of those years and still experienced an interruption. With support, 93.5% went through the same 500 years without a gap, a difference of 53.5 percentage points (paired 95% bootstrap interval 46 to 61).

## 5.2 When does an additional opportunity to practice help?

What difference would it make if we waited until the child was ten before providing for her practice? To make the comparison I first had to separate several changes I had made together in Figure 5. I started again with 200 fresh histories per condition, six four-step specialties and 40 people. In the last column of Table 1 I apply the same age restriction to production throughout, including in the original baseline.

Table 1. Percentage of bands able to make the tool at every annual observation over 1,000 years. Each row retains the changes introduced above it.

| Change | Rule introduced | All ages | Age 10 and over |
| --- | --- | --- | --- |
| A | Original baseline | 18.0% | 2.5% |
| B | Age-specific survival | 6.5% | 0.5% |
| C | Teaching and retries from age 10 | 5.5% | 0.5% |
| D | Extra practice at ages 0–9 | 86.5% | 26.0% |
| E | Charge a teaching slot for support | 88.5% | 29.5% |

Introducing the juvenile survival schedule while retaining the same expected lifetime actually reduced continuity. By far the largest change came when I offered younger learners additional attempts (81 percentage points, 95% interval 75 to 86.5). Charging a teaching slot for each supported learner subsequently changed continuity by two points (−4 to 8). These differences depend on the order in which I introduced the rules. The 18% and 88.5% in this series repeat the design of the 15% and 87% comparison on different seeds.

I then kept the survival schedule and the age at which people could teach and retry abandoned crafts fixed. In a further 200 histories per condition I offered twelve additional attempts a year for ten years, beginning either at birth or at age ten. Neither offer used a teaching slot. With no offer, 4% of the bands retained all six specialties throughout. With the earlier offer 89% did so, compared with 20% with the later one (difference 69 points, 95% interval 61.5 to 76.5).

Part of the advantage might seem to lie in having children available to help make the tool. Counting only producers aged ten or older, continuity was 34.5% with the earlier offer and 1.5% with the later one (difference 33 points, 26 to 39.5). A child could therefore contribute to the band’s subsequent ability to make the tool even if she spent her first ten years entirely out of production.

There is no age premium on learning in these calculations. A learner waiting for the later offer may die, master the skill or exhaust her budget for an episode before the offer arrives. Giving people the same opportunity on paper can leave them with quite different opportunities to use it. Whether an hour of practice at one age is worth more than an hour at another remains open.

## 5.3 Who knew the craft to begin with?

In the team comparison in Figure 5 the founding members of a team learning in sequence already know all six crafts. Each assigned specialist knows one. I therefore started every team of 25 with one skill per person and distributed the six crafts as evenly as possible. Without support the assigned specialists could produce the tool in 82.94% of late years and the team learning in sequence in 88.95%. With support the corresponding figures were 97.08% and 92.15%. The change in their relative position was 10.94 points (95% interval 9.21 to 12.76). None of the 200 supported bands of assigned specialists went through all 1,000 years without an interruption.

Must a specialist master a second craft to improve on the assigned arrangement? Allowing learners to reconsider their choice after failure while still limiting them to one skill raised availability to 93.57% without support and 98.35% with it. Allowing them to hold all six raised the figures to 99.99% and 100%. In a separate set of 100 paired histories without maintenance costs, the advantage of flexible over assigned one-skill learners was 11.38 points without support (9.64 to 13.22) and 0.98 points with it (0.45 to 1.52).

I also gave just one founder in a band of 40 the first specialty and distributed the other five among the remaining 39. For assigned specialists the proportion retaining all six skills throughout fell from 18% to 13.5% without support and from 88.5% to 83.5% with it. Every band could still make the tool at the outset. How such a band first acquired the repertoire is a different question.

## 5.4 How many people are enough?

The band size required for continuity in the simulations depends on the technology that the band maintains. Figure 6 gives the proportions of groups that maintain uninterrupted 1,000-year capability at each population size for technologies requiring 2, 6, 12 and 20 specialties of four steps apiece (200 runs per point, 95% Wilson intervals). Table 2 records the first band size at which 90% continuity is achieved at each of the eight complexity levels tested.

These crossings depend on the tested grid and on sampling variation in the observed rates. In the exploratory five-step stress test, none of 1,280 runs across 32 cells maintained uninterrupted capability. Each cell contained 40 runs, so zero observed successes still allows a nonzero probability of continuity.

![Figure](figures_v3/image6.png)

Figure 6. Uninterrupted 1,000-year continuity as a function of group size for 2, 6, 12, and 20 four-step specialties (assigned roles, slot-costed support, 200 runs per point with 95% Wilson intervals). Dashed lines show adult-only production under supported practice; horizontal dotted line marks 90% continuity.

Table 2. First tested group size reaching 90% uninterrupted 1,000-year continuity (four-step specialties, assigned roles, all skilled ages contributing, 200 runs per point). Coarse grid values are observed crossings, not exact cutoffs.

| Upkeep per skill | One skill | Two skills |
| --- | --- | --- |
| 5 attempts | 91% | 100% |
| 8 attempts | 91% | 75% |
| 6 | 66 (finer sweep: 58) | 42 |
| 8 | 88 | 56 |
| 10 | 110 | 90 |
| 12 | 132 | 108 |
| 16 | 176 | 144 |
| 20 | 260 | 180 |

For a tool with six complementary four-step specialties the observed 90% continuity crossing in the coarser population grid is at 66 people in unsupported groups and 42 in supported groups (58 and 42 in the earlier, finer grid). At 42 with support the observed continuity rate is 92.5%, with a 95% Wilson interval of 88.0%–95.4% (which includes 90%). If there are five steps per specialty (b∗ = 5) in the stress test, no simulated band of any tested size maintains capability without interruption. The curves describe a dependence on the number of distinct skills. They do not establish that prehistoric bands needed a minimum of 42 people.

To see how readily a crossing might move, I resampled whole seed histories 10,000 times, retaining each seed across the population grid. For six specialties with support, the first observed crossing occurred at 42 people in 9,249 resamples and at 54 in the remaining 751. For twenty specialties without support it occurred at 220 in 2,914 resamples and at 260 in 7,086. Resampling cannot tell us what happens at the intervening sizes we never tried.

## 5.5 The cost of a backup

A person with two skills has twelve ordinary practice attempts a year. If each skill takes five to keep current, she can maintain both with two attempts to spare. At eight apiece she is four short. I compared these two cases under the same rule for losing a skill when practice falls short. Each person in the comparison can reconsider which craft to learn.

Table 3. Uninterrupted capability in supported bands of 40 over 1,000 years. Figures are percentages of 100 paired histories per condition. The last column gives the change from allowing a second skill and its pointwise 95% paired bootstrap interval in percentage points.

| Maintenance regime | 1 flexible skill | 2 flexible skills (backup) | Adult-only continuity (2 skills) |
| --- | --- | --- | --- |
| Modest upkeep + 1% annual loss (mid) | 32% (24–42%) | 97% (92–99%) | 76% |
| Upkeep exceeds ordinary practice (highoverload) | 91% (84–95%) | 75% (66–82%) | 21% |

The advantage of keeping a second skill fell by 25 percentage points (95% interval −34 to −17). I stipulated that a shortfall placed each skill at risk. What I wanted to find out was whether the band could still gain enough from having a second person available to compensate for the additional losses. In these two cases the answer changes. The comparison gives us no empirical estimate of the cost of keeping a craft current.

The choice of a forgetting rule matters. With modest upkeep and an independent 1% annual probability of losing each skill, continuity rose from 32% to 97% on allowing a backup. The one-skill worker in Table 3 has no such annual risk when she can meet upkeep. Nor need the arrangement that best preserves production yield the most output. At 25 people with support and no extra costs, a hypothetical 50% productivity premium for one-skill workers reversed the output ranking without changing what anyone learned.

## 6. Archaeological Repertoires and Distinguishing Mechanisms

## 6.1 Negative null result on presence-absence toolkits

Paige and Perreault (2024) code the manufacturing procedures in 64 archaeological-coded sequences spanning the Pleistocene and Holocene, including a Hawaiian adze reconstruction. When I take those procedures as presence-absence data, 46 of the 50 post-600 ka sequences fall on the solver's mathematical floor (b∗ = 2). Neither a fixed-margin Curveball shuffle (p = 0.930) nor a count-matched date shuffle (p = 0.505) provides evidence that the mean bottleneck is unusually low under its stated null. The problem with this form of evidence is that it identifies which procedures have been documented within an assemblage. It does not identify how many separate techniques a learner must acquire simultaneously to execute a new craft, so the procedure count alone cannot tell us if the hardest step in learning had become shorter.

## 6.2 Accessibility in reconstructed craft repertoires

To illustrate what happens if skills in organic crafts are carried over to other technologies, I applied the minimum-bottleneck solver to six craft repertoires reconstructed in the literature. These range from 2.6 Ma Oldowan flakes to 300 ka wooden spears from Schöningen, 71 ka heat-treated microliths from Pinnacle Point (Brown et al., 2009), 70 ka compound adhesives from Sibudu (Wadley et al., 2009), 70 ka MSA hafted spears and 64 ka Sibudu bows and arrows (Lombard & Haidle, 2012). The solver examines changes in sets of mastered components without requiring the steps of an individual craft to be performed in prerequisite order. It thus describes the structure of a reconstructed repertoire and does not give an estimate of actual trials needed by prehistoric learners.

![Figure](figures_v3/image7.png)

Figure 7. Accessibility in reconstructed Paleolithic craft repertoires. Panel A: minimum-bottleneck jump across six craft sets with no shared repertoire (nominal phases), stone and fire alone, and the full reconstructed organic repertoire. Panel B: sensitivity across all 512 equally weighted subsets of organic intermediates for the MSA bow-and-arrow set (holding stone and fire fixed), yielding a median bottleneck of 5 phases.

With only stone and fire skills shared, the 19-phase MSA bow and arrow's bottleneck falls from 19 to 14 phases (Figure 7). There are several organic intermediates, such as ochre kits known at 164 ka Pinnacle Point and 100 ka Blombos (Marean et al., 2007; Henshilwood et al., 2011), wooden shafts from Schöningen and cordage from ~41–52 ka Abri du Maras (Hardy et al., 2020). The latter two sites are treated strictly as proxies for the existence of perishable Pleistocene crafts under preservation bias, without positing local precursors to the South African MSA.

Including the entire organic repertoire reduces the bottleneck to 3 phases. Some intermediate components are of uncertain standalone utility, so an exhaustive ablation uses all 512 equally weighted organic subsets with stone and fire held constant. The median bottleneck for the bow and arrow is 5 phases (Figure 7B). These 512 subsets are for sensitivity analysis, and cannot be read as historical frequencies. Nor are operational phases equivalent to the five-option search steps. In these reconstructions, omitting perishable crafts from the repertoire increases the apparent learning leap involved in a composite tool.

How much of what she knows about making a net can a learner use in making a bowstring? In Figure 7 I varied the crafts available to her. I now give her access to all 13 intermediate crafts and vary how much she can carry from one to another. On completing an intermediate craft she retains each of its phases for use elsewhere with probability p. I draw once for each craft and phase. Once she has acquired a transferable skill she keeps it.

Across 1,000 paired draws the median bottleneck for the bow was 19, 10, 6, 4 and 3 phases at transfer probabilities of 0, 0.25, 0.50, 0.75 and 1. At 0.50 it ranged from 3 to 11. Requiring the learner to complete certain crafts before beginning others, including cordage before the bowstring, left the result unchanged in every paired comparison (Appendix B.9). This imposes an order on products. The order of operations within each product remains unspecified.

If a learner can ignore a newly available craft, adding it cannot make the easiest route harder. The question of archaeological interest is how far the difficulty falls and which skills make the difference. The three-phase result assumes complete transfer. We have little evidence with which to choose a transfer probability or decide whether two apparently similar operations demanded the same proficiency.

## 6.3 Evidence that could distinguish the mechanisms

How might we distinguish the contributions of population size, shared crafts, workshop persistence and early practice in archaeological and paleoanthropological data? Several kinds of evidence would bear on this.

Novice skill versus chronological age. At Upper Paleolithic Solvieux the spatial pattern of unskilled knapping refits around masters' hearths allows the practice of apprentices to be inferred (Grimm, 2000). Novices identified by their motor skills cannot automatically be identified as children or adolescents of a particular age.

The age at which juveniles could contribute. Fossil dental histology indicates a prolongation of childhood growth among Middle and Late Pleistocene Homo (Smith et al., 2010). The recent work on early Homo at Dmanisi, however, suggests a mosaic evolution of extended dental and somatic development before the appearance of Homo sapiens (Zollikofer et al., 2024). A test of the support for early practice therefore needs evidence of what juveniles do in the workshop, as well as their life-history timing.

Apparent interruptions in the record. In earlier simulations of archaeological sampling on the South African coast (calibrated to 17 excavated sites), a continuous tradition with no actual loss gave rise to repeated apparent gaps of at least 5,000 years in 70% of the simulated archaeological records (RESULTS_p18.md). The apparent "flickering" of MSA technologies could thus reflect episodes of genuine loss or the sparse sampling of largely continuous traditions.

Recovery through contact with other bands. The groups modeled in this paper are closed. Seasonal congregation of bands (in earlier runs lunar scheduling improved the accuracy of meetings by 26% at intervals of 120 days), coastal dispersal out of Africa and reintroduction of a missing skill from a neighboring band remain hypotheses to be investigated.

## 7. Discussion and Limitations

A child who takes up cordage rather than adhesive making could spend her entire working life as a specialist. What matters for the band is whether she takes up the craft somebody will be needed to perform. The results in Table 4 suggest why we might reach quite different conclusions about the usefulness of specialization according to when that choice is made, what the learner knows about the work of others and how often she can reconsider it.

Table 4. What changes across the experiments? Several models share a learning process. Agreement among them gives us a check on the assumptions I varied.

| Claim | Evidence in this package | Judgment & scope limit |
| --- | --- | --- |
| Population size | Larger groups more often retained a full set of specialists. | At a bottleneck of five, raising population changed individual prevalence little. |
| Timing of practice | Continuity at 40 people was 89% with the early offer and 20% with the later one. | Actual attempts used can differ. The model gives no biological advantage to children. |
| Choice of craft | At 25 people, flexible one-skill learners exceeded assigned specialists in availability with and without support. | Both observe scarcity. Only the flexible learner can reconsider. |
| Backup skills | The advantage of a second craft changed from +9 to −16 points. | The model specifies how inadequate upkeep leads to loss. |
| Transfer between crafts | The median bow bottleneck fell from 19 phases to 6 at half transfer and 3 at full transfer. | The phases and the transfer rule depend on the reconstruction. |

Model years, attempt budgets and maintenance costs are hypothetical (without calibration to calendar time or calories). The tau = 10 schedule can provide up to 24 physical attempts annually instead of 12 when support and an eligible target are available, charges only A = 12 to the budget and raises adult mortality hazard slightly to hold expected lifespan at 45.5 years. The workshop traces are free to read and accurate, whereas companion runs suggest that noisy or misleading traces quickly reduce the benefit. Flexible learners know which skills are scarce, with no cost of obtaining accurate information. Neither the number of years a band can make a tool nor its uninterrupted coverage of skills traces the actual transmission of knowledge from teacher to learner; a lost skill can be learned again independently.

I have held expected lifetime constant. The expected number of adult periods from birth falls from 45.5 to about 36 when the juvenile stage lasts ten years. The fixed age comparison in Table 1 allows us to distinguish who can contribute from who has learned the craft. It leaves open how children in a particular community actually divided their time.

Suppose we visited a band on a single occasion and found it making the tool. We would have been very likely to do so under either arrangement in Figure 5. To discover what the additional practice had bought the band we would have had to ask when it last found itself unable to make one of the parts. To establish who taught whom we would have to ask a different question again.

## Appendix A. Model Variables Anchored to the Literature

| Symbol | Meaning | Baseline / Tested Values | Literature Anchor |
| --- | --- | --- | --- |
| N | Band size (total living members) | 6–260 (core: 10, 25, 40, 50, 100, 200) | Ethnographic foraging bands (~25–50; Marlowe, 2005; Henrich, 2004) |
| V | Plausible settings per hidden step | 5 (one works) | Stylized opaque combinatorial search |
| b∗ | Minimum-bottleneck jump (hardest unlearned leap) | 2, 3, 4, 5 (empirical: 2–19) | Weak-link capability proximity (Hidalgo, 2025) |
| A, bonus | Base annual attempts & supported juvenile bonus | A = 12/yr; bonus = 12/yr (left = 24/yr) | Monthly practice cadence; subsidized youth window |
| c_att, f, B | Step attempt cost, failure penalty, personal budget | 0.1/step, f = 1, B = 100 | Finite foraging-time opportunity cost |
| m | Mentor teaching multiplier | 2.0x (benchmarks: 2.0x–3.3x) | Stone-flaking experiments (Morgan et al., 2015; Cataldo et al., 2018) |
| cap | Shared teaching + youth-support slots per skilled adult | 3 slots/adult/year | Finite adult provisioning and mentoring time |
| tau | Supported early-practice window | 0 vs. 10 model years | Extended human juvenility (Kaplan et al., 2000; Smith et al., 2010) |
| q_0, q_j, q_a(tau) | Annual survival probabilities (constant mean life L = 45.5) | q_0 = 0.9780, q_j = 0.9890, q_a(10) = 0.9751 | Constant-lifespan life-history control |
| rho, dwell | Workshop trace renewal rate & camp residence duration | rho in {0.05, 0.5}; dwell in {1, 10} yrs | Persistent places & mobile camps (Marean, 2014) |
| c_youth | Surplus food cost per supported youth (Test 2 / 2b) | 0, 10, 30, 60, 150, 200, 250, 350 | Endogenous surplus reinvestment (Hidalgo & Stojkoski, 2025b) |
| M, k_mod | Number of specialties & hidden steps per specialty | M in {2..20}, k_mod in {3, 4, 5} | Distributed personbytes & O-ring assembly (Kremer, 1993; Hidalgo & Stojkoski, 2025a) |

## Appendix B. Formal Mathematical Specification

## B.1 Individual Opaque-Recipe Search

In a craft with k hidden steps still to be learned, the search space is S(k) = V^k. For discrete search without feedback in one episode, the cumulative probability of discovery after n effective attempts is F(n) = min(1, floor(n) / S(k)). Each budget-charged attempt draws c_att * k * (1 + f) from the personal budget B = 100. Supported bonus attempts are exempt. Once spent >= B the learner abandons the craft and begins a fresh episode after a 5-year retry cooldown.

## B.2 Minimum-Bottleneck Accessibility (b∗)

Let R be a bitmask for the repertoire and C_j the set of components needed in craft j. The additional unlearned components are counted as Delta(j | R) = |C_j \ R|. The minimum-bottleneck jump b∗(target) is the smallest integer b for which repeatedly adding the crafts satisfying Delta(j | R) <= b will eventually reach target from the empty set. Monotone fixed-point binary search and exhaustive Dijkstra search give identical results. The unordered component-set solver in empirical/directed_chains.py uses assembly_extra = 0 and leaves prerequisite order within the craft unspecified.

## B.3 Mentor-Slot Conservation

A skilled adult has cap = 3 slots per year shared between teaching and support. With slot-costed support (moderate in Tests 1 & 3 and strict in v3), a supported youth costs 1 slot, after which available slots may be used for teaching (m = 2 multiplier). The model asserts per-adult conservation each year: debit_i + used_teaching_i + remaining_i = cap, with 0 <= used_i <= 3.

## B.4 Mobile Workshop Traces

The trace strength at a site is s(y) in [0, 1], with the effective number of hidden steps given by h_eff = k * (1 - 0.5 * s(y)). At occupied camps traces renew at annual rate rho, and at unoccupied camps they decay exponentially. The episode progress in residence_v3.py accumulates as progress_i += (A + bonus) * mult * V^(-h_eff), with h_eff updated when the band moves and when traces renew.

## B.5 Endogenous Surplus Financing (Tests 2 & 2b)

In Tests 2 and 2b, annual surplus S_band(y) is the sum of foraging payoffs from tools held by adults, with target payoff multiplied by bonus in {1, 3}. When c_youth = 0, all living youths (age < tau) receive support. At c_youth > 0, the number receiving support is capped at floor(S_band(y) / c_youth). In Tests 2 and 2b, support is limited by food surplus, and in test2_reinvestment.py supported youths do not use adult teaching slots.

## B.6 Constant Expected Lifespan & Juvenile Attempt Schedule

To hold expected lifespan fixed as the number of juvenile years is increased, the annual probability of adult survival q_a(tau) is obtained from:

q_a(tau) = 1 - (q_j^tau) / (L - sum_{a=0}^{tau-1} q_j^a)  (B5)

This gives L = 45.50185 model years (q_a(10) = 0.975133 vs. q_0 = 0.978023). Each year in which the learner is a supported youth (age < tau) there are bonus = 12 extra physical attempts (left = A + bonus = 24). Only the baseline A = 12 are charged to personal budget B.

## B.7 Collective O-Ring Availability & Continuity

For a technology requiring M specialties, C(y) = 1 if and only if every specialty m in {1..M} is held by at least one eligible member before deaths in year y (in the original comparisons, either all living ages or those aged at least tau, with the adult cutoff at 10 under support and 0 without it). Otherwise C(y) is 0. Late availability is the mean of C(y) over y = 500..999, and uninterrupted continuity holds if min_{y=0..999} C(y) = 1. In Table 1 and the later timing comparison I score production twice, first counting all holders and then only those aged at least ten, regardless of tau.

## B.8 Founders, assignment and the order of events

In the December follow-up all founders start at age ten. Under the original distribution, assigned and flexible one-skill founders divide the six crafts cyclically. Sequential and flexible six-skill founders hold all six. I also start everyone with one craft, either in a balanced distribution or with one holder of the first craft and the remaining founders distributed cyclically over the other five. The balanced distribution duplicates the original for the two one-skill arrangements.

Where forgetting applies I draw losses before teaching. I shuffle the order of the people in the band, allocate support from the available teaching slots where required and let each person work in turn. A flexible learner chooses among the least represented eligible crafts at the start of an episode, with random ties. The next learner can observe a skill just acquired. The fixed sequence instead takes the first eligible craft in a common order. I record coverage after learning and before mortality. Each death brings in a new learner. I assign incoming specialists a scarce craft using counts among the survivors, with ties settled at random.

In the exploratory comparisons in Table 3 a change of craft costs up to six remaining practice units. For h skills at a fee of f units each, annual loss risk per skill is zero if hf ≤ 12 and 0.25 × (1 − 12/(hf)) otherwise. I assess this risk against ordinary capacity before adding any bonus. I then deduct upkeep on the remaining skills from the time available for practice, including the bonus. In the separate 1% comparison each skill costs three units and loss occurs independently of the shortfall.

## B.9 Transfer and prerequisites

For each draw I fix a random number for every intermediate craft and phase and reuse it at all five transfer probabilities. At a proposed bottleneck I complete each eligible craft once and pool its transferable phases, iterating until no further craft qualifies. The ordered version requires a flake before an unstrung bow, a shaft before an arrow shaft, cordage before a bowstring and fire before adhesive. A hafted arrow requires a bladelet, adhesive, arrow shaft and bowstring. The final target requires the unstrung bow, bowstring and hafted arrow. These are illustrative restrictions. A separate search over states agreed in 40 checks.

## Appendix C. Code Architecture, Archive Integrity, and Reproduction

The simulation code, individual histories and verification files are in the Pinnacle Point repository on the explore/ecology-acquisition-theory branch. The December 23 experiments are archived at commit 9f631d3c in publication/theory/followups/dec23.

## C.1 Protocol Provenance (Original Suites vs. Follow-up Archive)

The archive distinguishes the original prospective suites from the retrospective controls and exploratory stress tests. Some of the runs use the same engines and replay original seeds, so adding counts from the two layers without deduplication would overcount the simulated histories.

## Original prospective suites (commit d94e0b34):

publication/theory/three_way_v3/ — 28,800 validation + 4,800 calibration mobile-workshop worlds (SHA256SUMS verified; 5/5 unit tests pass).

publication/theory/hidalgo_three_way/ — 27,000 worlds across Tests 1 (4,800), 2 (6,000), 2b (7,200), and 3 (9,000) (SHA256SUMS verified; 19/19 unit tests pass).

publication/theory/empirical/ — Paige & Perreault (2024) 64-sequence null analysis (analyze.py) and 6 reconstructed Paleolithic craft repertoires (directed_chains.py).

Follow-up sensitivity & continuity archive (commit 7380c895, publication/theory/followups/, 90 manifest files SHA-256 verified):

followups/previous/ — 33,750 retrospective control runs (including n50.csv, t1.csv, thresholds.csv, and the 512-subset bow-and-arrow ablation repertoire.csv).

followups/bands/ — 22,200 finer band-size runs (Runs.csv, Percentages.csv).

followups/study/ — 47,920 runs in the earlier pooling study (24,320 population-sweep histories summarized in grid.csv, 12,000 maintenance/cost histories summarized in cost_summary.csv, 3,600 fresh 200-seed comparisons in check rows, and 8,000 exploratory refinement/overload follow-ups; 5,000 paired bootstrap resamples with pointwise 95% intervals in paired.csv).

## C.2 Experiments of 23 December 2026

I archived the new work under publication/theory/followups/dec23. The study directory contains the exploratory plan, 24,000 rows covering the five schedules, two band sizes, four learning arrangements and three founding distributions (seeds 2312700–2312899). After inspecting these results I ran the three timing conditions on seeds 2313000–2313199 (600 rows). The offer beginning at age ten lasts through age 19. In these runs ordinary teaching still requires a slot. Founders already hold their assigned skill.

Within a comparison I reuse mortality draws and seed values. Subsequent learning draws can diverge. I resample whole matched seeds 10,000 times for the new contrasts and population crossings. For additional comparisons from the earlier archive I use 20,000 resamples in archive.py. Rows sharing seeds or duplicating founder conditions supply no additional independent replications. The transfer directory contains the 1,000 paired draws at five transfer probabilities under two orderings.

## C.3 Verification and reproduction

From publication/theory/followups/dec23 run python3 archive.py. In study run python3 run.py, python3 analyze.py, python3 timing.py and python3 timing_summary.py in that order. In transfer run python3 experiment.py. The accompanying README gives software versions and output definitions.

Verify follow-up archive integrity: cd publication/theory/followups && sha256sum -c SHA256SUMS

Run directed-chain tests: python3 -m unittest discover -s publication/theory/empirical -p 'test_directed_chains.py' -v. Download the source CSV as specified in empirical/README.md, then run: python3 publication/theory/empirical/test_solver.py /path/to/paige-data.csv

Run v3 mobile-workshop unit tests: python3 -m unittest discover -s publication/theory/three_way_v3 -p 'test_*.py' -v

Run three-mechanism suite unit tests: python3 -m unittest discover -s publication/theory/hidalgo_three_way -p 'test_*.py' -v

Replay 24 original follow-up verification cases: cd publication/theory/followups/study && python3 verify.py

## Appendix D. Supplement: Over-Aspiration Traps and Social-Threshold Freezes

In the companion open-ended ratchet runs (publication/theory/acquisition/), raising the technology ceiling without screening by budget lowers maintained complexity from 18.88 to 9.93 steps. Learners spend their finite budgets on unreachable innovations. Adding a 5-year cooldown before retries in the absence of screening further lowers complexity (9.63 → 7.43), while adding budget-feasibility screening to the retries raises it from 22.08 to 53.55. In further runs, requiring a newly discovered craft to be practiced by 25% or 50% of adults before it is copied stops accumulation at level 1. The runs suggest why recovery from a gap may depend on learners recognizing which innovations they can afford or having intermediate skills in their repertoire from which to start.

## References

Brown, K. S., Marean, C. W., Herries, A. I. R., Jacobs, Z., Tribolo, C., Braun, D., Roberts, D. L., Meyer, M. C., & Bernatchez, J. (2009). Fire as an engineering tool of early modern humans. Science, 325(5942), 859–862.

Cataldo, D. M., Migliano, A. B., & Vinicius, L. (2018). Speech, stone tool-making and the evolution of language. PLOS ONE, 13(1), e0191071.

Grimm, L. (2000). Apprentice flintknapping: Relating material culture and social practice in the Upper Paleolithic. In J. Sofaer Derevenski (Ed.), Children and Material Culture (pp. 53–71). Routledge.

Hardy, B. L., Moncel, M.-H., Kerfant, C., Lebon, M., Bellot-Gurlet, L., & Mélard, N. (2020). Direct evidence of Neanderthal fibre technology and its cognitive and behavioral implications. Scientific Reports, 10, 4889.

Henrich, J. (2004). Demography and cultural evolution: How adaptive cultural processes can produce maladaptive losses—the Tasmanian case. American Antiquity, 69(2), 197–214.

Henshilwood, C. S., d'Errico, F., van Niekerk, K. L., Coquinot, Y., Jacobs, Z., Lauritzen, S.-E., Menu, M., & García-Moreno, R. (2011). A 100,000-year-old ochre-processing workshop at Blombos Cave, South Africa. Science, 334(6053), 219–222.

Hidalgo, C. A. (2025). The Infinite Alphabet: How Humans Built a Universe of Information. PublicAffairs.

Hidalgo, C. A., & Stojkoski, V. (2025a). Knowledge is non-fungible: How the division of knowledge shapes economic complexity. Working paper (arXiv:2506.18829).

Hidalgo, C. A., & Stojkoski, V. (2025b). Weak-link production and capability traps in economic development. Working paper (arXiv:2512.10672).

Kaplan, H., Hill, K., Lancaster, J., & Hurtado, A. M. (2000). A theory of human life history evolution: Diet, intelligence, and longevity. Evolutionary Anthropology, 9(4), 156–185.

Kremer, M. (1993). The O-ring theory of economic development. Quarterly Journal of Economics, 108(3), 551–575.

Lombard, M., & Haidle, M. N. (2012). Thinking a bow-and-arrow set: Cognitive implications of Middle Stone Age bow and stone-tipped arrow technology. Cambridge Archaeological Journal, 22(2), 237–264.

Marean, C. W. (2014). The origins and significance of coastal resource use in Africa and Western Eurasia. Journal of Human Evolution, 77, 17–40.

Marean, C. W., Bar-Matthews, M., Bernatchez, J., Fisher, E., Goldberg, P., Herries, A. I. R., Jacobs, Z., Jerardino, A., Karkanas, P., Minichillo, T., Nilssen, P. J., Thompson, E., Watts, I., & Williams, H. M. (2007). Early human use of marine resources and pigment in South Africa during the Middle Pleistocene. Nature, 449(7164), 905–908.

Marlowe, F. W. (2005). Hunter-gatherers and human evolution. Evolutionary Anthropology, 14(2), 54–67.

Morgan, T. J. H., Uomini, N. T., Rendell, L. E., Chouinard-Thuly, L., Street, S. E., Lewis, H. M., Cross, C. P., Evans, C., Kearney, R., de la Torre, I., Whiten, A., & Laland, K. N. (2015). Experimental evidence for the co-evolution of hominin tool-making teaching and language. Nature Communications, 6, 6029.

Page, S. E. (2018). The Model Thinker: What You Need to Know to Make Data Work for You. Basic Books.

Paige, J., & Perreault, C. (2024). 3.3 million years of stone tool complexity suggests that cumulative culture began during the Middle Pleistocene. Proceedings of the National Academy of Sciences, 121(26), e2319175121.

Powell, A., Shennan, S., & Thomas, M. G. (2009). Late Pleistocene demography and the appearance of modern human behavior. Science, 324(5932), 1298–1301.

Rossetti, M. D. (n.d.). Simulation modeling and Arena (3rd open text ed.), Chapter 3. https://rossetti.github.io/RossettiArenaBook/03-Chapter3.html

Smith, T. M., Tafforeau, P., Reid, D. J., Pouech, J., Lazzari, V., Zermeno, J. P., Guatelli-Steinberg, D., Olejniczak, A. J., Hoffman, A., Radovčić, J., Makaremi, M., Toussaint, M., Stringer, C., & Hublin, J.-J. (2010). Dental evidence for ontogenetic differences between modern humans and Neanderthals. Proceedings of the National Academy of Sciences, 107(49), 20923–20928.

Wadley, L., Hodgskiss, T., & Grant, M. (2009). Implications for complex cognition from the hafting of tools with compound adhesives in the Middle Stone Age, South Africa. Proceedings of the National Academy of Sciences, 106(24), 9590–9594.

Zollikofer, C. P. E., Beyene, Y., Lordkipanidze, D., & Ponce de León, M. S. (2024). Dental evidence for extended growth in early Homo from Dmanisi. Nature, 635, 906–911. https://doi.org/10.1038/s41586-024-08205-2
