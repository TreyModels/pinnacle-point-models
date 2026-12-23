# The Ecology of Cumulative Technological Knowledge

Learning a Craft and Keeping It in the Band

Dr. Trey Menefee Working Paper · 23 December 2026 Code & verified archives: github.com/TreyModels/pinnacle-point-models (explore/ecology-acquisition-theory)

## Abstract

How often would we have to visit a community to discover that it had lost the ability to make a tool? I assigned each of 40 people in a simulated band one of six complementary crafts. Across 200 such bands the tool could be made in an average of 98.7% of the last 500 years. Only 40% could make it every year. I examine how the division of labor, the time available for learning and the usefulness of what people already know bear on this distinction. Offering ten years of additional practice from birth gave more bands uninterrupted coverage of the six crafts than offering it from age ten in all 20 combinations of practice budgets and waiting periods when failure gave no indication of which step was wrong. With 125 ordinary attempts and a five-year wait before a retry, learners used 74 of the 120 additional attempts offered early and 29 of those offered later. With average use approximately equal, the difference in continuity was 18 percentage points. Counting only practitioners aged ten or older reduced it to 2.3 points. When learners could identify their mistakes and try again at little cost, almost all bands retained the six crafts without support. Even where someone could make each part every year, the people making it sometimes had no identifiable connection through their tutors to the founding practitioners.

## 1. Introduction

Suppose we visit a small community once a year for 500 years and ask whether anybody can make a bow and arrows. In all but six or seven years somebody can. How long has the community been able to make a bow and arrows? We could have come upon the last few years of a very long interruption at the beginning of our visits. We might equally well have witnessed the loss and recovery of the craft half a dozen times.

There is a further difficulty. One person knows how to make a bow, another how to twist plant fiber into cordage for the string and a third how to prepare a compound adhesive. It takes the death of only one of them to interrupt production. It may take considerably less time to teach a child who already makes cordage for nets and snares to make a bowstring than it took the first person to learn to make cordage. Just how difficult a bow and arrows is to make depends in part on whom we ask.

I am interested in what a band gains by providing for that child while she practices. By the time she would otherwise have taken up the craft, she might have learned it in the ordinary course of her work. She might also have lost the one person in the band who could have taught her. In either case an offer of ten years of practice made at one age has a different value from the same offer made at another.

Three research traditions address how small societies acquire and retain complex technologies. Demographic models concern the size and connectedness of populations (Henrich, 2004; Powell et al., 2009). Work on capability networks and economic complexity considers intermediate skills transferable to other crafts, material traces at workshops, and the distribution of knowledge across specialists ("personbytes", Hidalgo, 2025; Hidalgo & Stojkoski, 2025a, 2025b). Life-history models emphasize the unusually long, adult-provisioned period of learning in humans (Kaplan et al., 2000; Smith et al., 2010). As these traditions tend to have their own stylized models they seldom examine the mechanisms on the same computational grounds.

Following Page (2018), I use several models because the question changes with the scale of analysis. Population growth can increase the probability that somebody in a band discovers a technique without greatly increasing each person's probability of mastery. If production depends on complementary specialists, the same increase in population can prevent interruptions. Disagreement among models thus helps establish which assumptions matter to each outcome.

The distinction has some bearing on what we can infer from a succession of similar artifacts. A community can make the same tool on two occasions, lose a craft in the interval and recover it independently. In the models I can ask who knew how to make each part, when each person died and whom the next practitioner encountered while learning. An archaeologist seldom has the benefit of any one of these observations.

## 2. Learning Mechanics, Thresholds, and Outcomes

## 2.1 How an opaque recipe is learned

Imagine a craft such as heat-treating silcrete, preparing a compound ochre adhesive or making a hafted weapon, in which every hidden step has V = 5 possible settings and only one of them works. If a learner is trying to discover three hidden steps together and does not know which step was at fault when an attempt fails, the learner must search a space of 5^3 = 125 combinations (63 attempts on average). Suppose the three steps can each be learned through a craft with a use of its own, and that the skills learned in these crafts can be reused. The learner needs to search at most 5 + 5 + 5 = 15 combinations, and the mean is now 9 attempts instead of 63 (at most 15 instead of 125).

The learnability of a craft depends in part on its minimum-bottleneck jump (b∗), the largest number of hidden steps still to be learned together along the easiest path through the existing crafts. The nominal length of a recipe can thus greatly exceed the hardest step in acquiring it.

In the individual-learning baseline, each agent has A = 12 attempts per model year and a finite acquisition budget (budget = 100, at 0.1 per step per attempt, plus the cost of repeating the original effort after a failure, f = 1). Upon exhausting the budget there is a 5-year cooldown. Teaching from a skilled adult multiplies progress (m = 2, informed by experimental flaking benchmarks of roughly 2.0x–3.3x, Morgan et al., 2015; Cataldo et al., 2018), subject to the adult's cap of three slots (cap = 3). Figure 1 gives four ways in which conditions at a camp alter the search problem: teaching, reusable crafts, informative workshop traces and persistent sites where traces renew. Ten years of supported early practice (tau = 10) vary the learning opportunity over the life cycle.

![Figure](figures_v3/image1.png)

Figure 1. The baseline opaque-recipe learning problem and the four ecological levers that reshape it at the camp level: teaching (m), reusable stepping-stone skills (lowering b∗), informative physical traces left at workshops, and persistent places where traces renew rather than decay. Extended early practice (tau) acts across the life cycle by adding supported juvenile attempts while holding expected lifespan constant.

## 2.2 What survives?

Because the models concern different senses in which a skill can persist, the results specify whose skills are counted, over what period and whether young learners can contribute to production.

Prevalence (all ages vs. adult prevalence): The proportion of living members of the group who hold the skill, averaged across the final 500 model years (y = 500–999). In the original experiments adult prevalence counts people aged at least tau. Under tau = 10 this means age 10 or older, while under tau = 0 all living ages count as adult. Early skill acquisition changes the composition of the group being counted.

Availability: The proportion of the final 500 model years in which the group could produce the whole technology, with each of the specialties held by at least one member before the deaths in that year. The group may subsequently recover skills following gaps.

Continuity. I count the bands in which somebody holds each required skill at every annual observation and divide by the number of histories. Unless otherwise specified I use all 1,000 observations. I also make the comparison over the last 500 years alone. A skill lost after one observation and recovered before the next escapes this measure.

Majority criterion: Mean late prevalence of at least 50%. The persist flag in the original single-head trap experiment (Test 1) required both continuity and attainment of that majority criterion. Reporting the two separately allows us to see cases where the craft survives among a minority.

Rossetti (n.d., Section 3.2.2) notes that “The data within a replication may or may not be independent.” I distinguish observations within each finite-horizon history from observations across independently generated histories. I first calculate the outcome for each simulated band and use the separate histories for estimates of continuity and uncertainty. The paired bootstrap resamples matched seeds, and the Wilson intervals describe Monte Carlo variation at individual settings. Neither includes uncertainty about the prehistoric values of model inputs.

For an estimated proportion near one half, the Monte Carlo standard error is about 3.5 percentage points with 200 independent histories, 5 with 100 and 7.9 with 40. I report pointwise intervals. I use fresh seeds for selected comparisons suggested by the simulations and distinguish these exploratory comparisons from the prospective designs in Appendix C.

In a band of 40 I assign each founder one of six crafts, with the numbers in each craft differing by at most one. A new member takes up a craft in short supply. For the comparisons of starting ages I hold survival by age fixed and allow people to teach and resume an abandoned craft from age ten. Each person has twelve ordinary attempts a year. An attempt at a four-step craft costs 0.8 units, so that a budget of 100 buys 125 attempts. A learner who exhausts it in her eleventh year may have to wait five years to try again. Much of an offer made at ten can fall in those five years.

I vary the budget per learning episode (50, 75, 100, 150 or 200 units) and the time to the next attempt after exhaustion (1, 3, 5 or 10 years). At each combination I compare no provision with twelve extra attempts a year for ten years beginning at birth, five, ten or fifteen. Provision costs no teaching slots in these comparisons. Ordinary instruction still takes a teacher’s time. I use the same 200 seeds in each condition and record the six crafts at each annual census before deaths.

How much practice would I have to offer the younger children for them to use as much on average as the older ones? For each combination I estimate use under the offer at ten, then narrow the range of possible early offers in nine steps using 20 pilot histories. I compare the resulting schedules in 300 fresh paired histories. I divide the number of additional attempts used by all births with 25 years of potential observation, including children who died. This leaves considerable room for differences in who practices, how much ordinary practice she gets and who teaches her.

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

Across 50 histories of a band of 25 moving annually between sites where traces renew rapidly, 86.74% of the population knew the craft in the late period when the young received support. With a general adult grant the figure was 74.29% and with an apprenticeship for unskilled adults it was 77.40%. These figures refer to free provision at constant expected lifetime. I charge any teaching time required by a general grant when the adult receives it. An apprentice qualifies only while she has a craft she can work on.

Per birth in cohorts observed away from the beginning and end of the simulation, the workshop accounts credited 59.94 extra attempts to the young, 10.70 to adults generally and 24.22 to apprentices. The accounts credit a whole annual allocation when an episode is active. In the absence of informative traces the difference could be quite small. Under the two arrangements that charged for support, the advantages of youth provision over apprenticeship in 200 paired histories were 0.17 percentage points (95% interval −0.25 to 0.58) and 0.13 (−0.30 to 0.56).

![Figure](figures_v3/image4.png)

Figure 4. Mobile workshop traces and endogenous surplus financing. Panel A: all-age prevalence under annual moves with and without informative traces (v3 validation, 28,800 worlds). Panel B: funded youth-years in the endogenous-surplus follow-up (Test 2b, 7,200 worlds) as per-youth food cost rises from 0 to 350 surplus units across disjoint (b∗ = 5), intermediate (b∗ = 4), and shared (b∗ = 3) networks.

## 4.1 Stepping-stone crafts finance early practice

What if adults have to feed learners from the surplus their crafts produce? Hidalgo and Stojkoski's (2025b) work on the reinvestment of surplus motivates this mechanism, without formal equivalence to their Riccati equations. In 7,200 worlds in Test 2b, youth support is constrained by food surplus instead of mentor slots (zero-cost baseline, Appendix B.5). At <= 60 units per youth (Test 2) just 0.004% of youth-years go unfunded across all runs (0.006% among paid cells). At 150–350 units the constraints bind (32.3% unfunded overall at cost 350 and 62.1% in 25-person disjoint bands, Figure 4B). At b∗ = 3, shared crafts fund +27.0 pp (N = 25) to +29.5 pp (N = 100) more youth-years than disjoint crafts. With b∗ = 4 and cost 350, a 3× target-tool surplus bonus increases funded youth-years by +25.8 pp (N = 25) and +30.7 pp (N = 100), and mastery by +5.2 to +5.8 pp. The positive bonus × scaffold interaction is +4.4 pp for N = 25 (largest at +5.5 pp at cost 250) and +4.9 pp for N = 100.

## 5. Specialization, Continuity, and the Cost of a Backup

A tailored hide garment, a composite harpoon or a bow-and-arrow set depends on several complementary specialties. If the band loses just one of them it cannot produce the whole tool. This is the weak-link or O-ring problem described by Kremer (1993) and Hidalgo and Stojkoski (2025a).

## 5.1 Who decides which craft a child will learn?

Suppose the band has only one person who knows how to prepare the adhesive. I can assign a newborn child to that craft. By the time she is in a position to learn it, two other people may have succeeded in making the adhesive and the last bowstring maker may have died. In both the assigned and flexible arrangements I assume that the band knows how many people hold each skill. What differs is when the learner can act on that information.

In a comparison with 50 seeds (Test 3, 9,000 worlds, six four-step modules), the assigned specialists pool their individual modules while solo generalists must each master all six. For 10-person bands of specialists the late availability is only 7.9%, against 49.2% for solo generalists. At N = 25, ten years of support reverse the ranking: among specialists, from 83.4% to 98.3% (97.4% slot-costed), and among solo generalists, from 88.1% → 90.9% (89.2% slot-costed). The respective increases in individual mastery are from 63% to 90% for specialists and 9% to 13% for solo learners mastering all six. At N = 50, uninterrupted continuity without support is 76% for specialists and 62% for solo generalists, rising with support to 100% and 70–74%, respectively.

The solo generalist has to make every part of the tool herself. What happens if several generalists can pool what they know? I compare a team learning in a fixed sequence with one in which each learner chooses a scarce skill at the beginning of a learning episode. Assigned specialists keep the craft allocated to them at birth. In Figure 5 all groups start with every craft represented and support draws on adult teaching time. Each estimate uses 200 histories.

If learners can form teams and there are 25 people, assigned specialists can produce the tool in 82.69% of late years in the absence of extra practice, compared with 87.97% for teams learning in a fixed sequence (−5.28 pp). When early practice is paid for in teaching time, availability rises to 97.31% and 91.44%, respectively (+5.87 pp for assigned specialists). This is a shift of +11.15 percentage points in their relative advantage (paired bootstrap 95% interval 9.05 to 13.27). If only adults can participate in making the tool, however, the supported difference becomes −0.12 points (−1.37 to 1.12). With flexible allocation of learning toward the skills that are scarce in the group, coverage of all specialties is 100% of observed late years under both practice schedules.

Both supported arms in the adult-only comparison use tau = 10. Across the practice schedules, however, the definition of adult eligibility changes along with practice and age-specific survival. The intervention therefore does not isolate the effect of juvenile practice alone.

At 40 people with assigned specialties, late availability rises from 98.74% to 99.95% with supported early practice. There is an appreciably larger difference in the number of groups that never lose a specialty over the course of the simulation. Across the 1,000 years, continuity rises from 15% to 87% (difference +72 percentage points, 95% interval 65 to 78.5). If only adults can make the tool, the supported continuity proportion falls to 30%. The required skills are counted before the deaths in each year, and once lost, may be regained through relearning.

![Figure](figures_v3/image5.png)

Figure 5. Teams pooling their skills. Panel A compares late availability in bands of 25. Panel B gives the proportion of bands of 40 with all six specialties represented at every annual observation for 1,000 years (200 histories per condition, 95% Wilson intervals). Under the original adult rule everybody qualifies without support and only people aged ten or older qualify with support.

How much of the difference between 98.7% availability and 15% continuity in Figure 5 arises from observing the bands for twice as long when measuring continuity? Restricting both measures to the last 500 years, I found that 40% of the unsupported bands could make the tool every year. Of the 200 bands, 111 could make it in at least 95% of those years and still experienced an interruption. With support, 93.5% went through the same 500 years without a gap, a difference of 53.5 percentage points (paired 95% bootstrap interval 46 to 61).

The death of the last practitioner may escape even an annual census. In 100 paired histories I recorded the holders of all six crafts both at the census and immediately after deaths. I also recorded each learner’s contacts with tutors during the episode in which she succeeded. A practitioner has a possible link to a founder if a tutor in that episode held such a link for the same craft. A contact tells us whom the learner could have learned from. She might have succeeded on her own.

With free provision from age ten, 14 of the 100 bands had every craft at each census. Ten retained every craft immediately after every round of deaths. Only nine had a practitioner of each craft with a possible link to a founder at every census. With provision from birth the corresponding counts were 93, 92 and 88. A band can therefore pass the annual test even when the last practitioner dies and somebody learns the craft in time for the next count.

## 5.2 When does an additional opportunity to practice help?

The arrangements in Figure 5 differ in several respects. Table 1 separates the contributions of survival, eligibility to teach and try again, additional practice and the use of a teaching slot to provide for a learner. Each row retains the rules in the rows above it. I use 200 paired histories of bands of 40 and count producers aged ten or older separately under every arrangement.

Table 1. Percentage of bands able to make the tool at every annual observation over 1,000 years. Each row retains the changes introduced above it.

| Change | Rule introduced | All ages | Age 10 and over |
| --- | --- | --- | --- |
| A | Original baseline | 18.0% | 2.5% |
| B | Age-specific survival | 6.5% | 0.5% |
| C | Teaching and retries from age 10 | 5.5% | 0.5% |
| D | Extra practice at ages 0–9 | 86.5% | 26.0% |
| E | Charge a teaching slot for support | 88.5% | 29.5% |

Allowing for juvenile mortality at the same expected lifetime reduced continuity. With the survival and eligibility rules in place, additional practice raised continuity by 81 percentage points (95% interval 75 to 86.5). Charging a teaching slot changed it by a further two points (−4 to 8). The size of each contribution depends on the order in which the rules enter the comparison.

At a budget of 100 and a five-year wait, 7% of bands retained the six crafts throughout 1,000 years without additional practice. With free provision from birth, 89% did so. Starting at five gave 37.5%, at ten 14.5% and at fifteen 17.5%. The earliest offer gave the highest observed continuity in all 20 combinations of budget and waiting time. There is little reason to expect each year of delay to cost the band the same amount. A learner of fifteen may be ready to try again after spending much of the preceding five years waiting.

Of the 120 additional attempts on offer, learners used an average of 74.16 when provision began at birth and 29.19 when it began at ten. Death, prior mastery and the wait before a new episode each reduced what the learner could use. When I reduced the early offer sufficiently to bring use to 29.34 and 29.19 attempts per birth respectively in the paired comparison, 35% of the bands with early provision kept all six crafts, compared with 17% of those with later provision. The difference was 18 percentage points (11.3 to 24.7). Counting only holders aged ten or older left 14 of 300 bands in the early group and seven in the later group, a difference of 2.3 points (−0.3 to 5.0).

![Figure](figures_v3/image8.png)

Figure 6. Difference in uninterrupted coverage of all six crafts between provision from birth and from age ten, in percentage points. Darker cells indicate larger advantages to starting early. Each cell compares 200 paired histories in A and 300 in B. In B I adjust the early offer separately for each cell. The largest difference in use is 0.56 attempts per birth.

At a budget of 100 (Figure 6), extending the wait from one year to ten increased the advantage of the early offer from 55.5 to 81.5 points. Halving the budget reversed the direction of this change. The advantage fell from 47.5 to 17.5 points. With fewer attempts before exhausting the budget, even a child receiving support from birth can spend much of her childhood waiting to try again.

At a budget of 50 and a one-year wait, bringing average use together still left a difference of 45.3 points (38.7 to 52.0). At 100 and a ten-year wait, the later group used fewer than seven of the additional attempts per birth. Reducing early provision to that level left 2.3% of the early and 3.3% of the later bands continuously capable (difference −1.0 point, −3.7 to 1.7). Here we learn very little about the relative merits of the two ages. Almost everybody lost a craft under either arrangement.

## 5.3 What can be learned from a mistake?

The learner in Figure 1 can fail to make the adhesive without knowing which part of the preparation went wrong. Suppose instead that she can identify one of her mistakes. I give each of four steps five possible settings. In one version a failed trial identifies an incorrect setting that the learner can rule out. In another she receives information about the success of each choice and occasionally tries an alternative. In a third she can copy one of a teacher’s settings, sometimes incorrectly, and receives feedback on her own work.

When a trial cost ten units of effort, 97% to 100% of the bands could make the tool throughout the simulation even without extra practice. There was very little left for an early start to accomplish. At twenty units, the advantages of starting at birth over starting at ten were 29 points with an identified error (21 to 38), 30 with separate rewards for each step (21 to 39) and 15 with imperfect copying (8 to 22). Each comparison uses 100 paired histories. I have no independent measure of how many trials at making a compound adhesive would correspond to either cost.

## 5.4 Who knew the craft to begin with?

In the team comparison in Figure 5 the founding members of a team learning in sequence already know all six crafts. Each assigned specialist knows one. I therefore started every team of 25 with one skill per person and distributed the six crafts as evenly as possible. Without support the assigned specialists could produce the tool in 82.94% of late years and the team learning in sequence in 88.95%. With support the corresponding figures were 97.08% and 92.15%. The change in their relative position was 10.94 points (95% interval 9.21 to 12.76). None of the 200 supported bands of assigned specialists went through all 1,000 years without an interruption.

Must a specialist master a second craft to improve on the assigned arrangement? Allowing learners to reconsider their choice after failure while still limiting them to one skill raised availability to 93.57% without support and 98.35% with it. Allowing them to hold all six raised the figures to 99.99% and 100%. In a separate set of 100 paired histories without maintenance costs, the advantage of flexible over assigned one-skill learners was 11.38 points without support (9.64 to 13.22) and 0.98 points with it (0.45 to 1.52).

I also gave just one founder in a band of 40 the first specialty and distributed the other five among the remaining 39. For assigned specialists the proportion retaining all six skills throughout fell from 18% to 13.5% without support and from 88.5% to 83.5% with it. Every band could still make the tool at the outset. How such a band first acquired the repertoire is a different question.

How would a learner know which craft the band was likely to lose? Among supported bands of 40, assigning a scarce craft at birth gave 88.5% continuity and allowing a new choice at each learning episode gave 94%. With counts in error by up to two practitioners the figures were 85.5% and 91%. With counts five years old they fell to 14.5% and 30%. Consulting only eight local positions in the band gave 54.5% and 70.5%. Each comparison uses 200 histories and allows each member to hold just one skill.

A learner who chooses again has little to gain from doing so at random. In supported bands of 25, assigned and flexible specialists choosing at random could make the tool in 69.81% and 69.55% of late years respectively (difference for flexible learners −0.26 points, −2.66 to 2.17). With current counts they could do so in 97.30% and 98.27%. A count five years old may direct several learners to a craft that others have since mastered.

## 5.5 How many people are enough?

The band size required for continuity in the simulations depends on the technology that the band maintains. Figure 7 gives the proportions of groups that maintain uninterrupted 1,000-year capability at each population size for technologies requiring 2, 6, 12 and 20 specialties of four steps apiece (200 runs per point, 95% Wilson intervals). Table 2 records the first band size at which 90% continuity is achieved at each of the eight complexity levels tested.

These crossings depend on the tested grid and on sampling variation in the observed rates. In the exploratory five-step stress test, none of 1,280 runs across 32 cells maintained uninterrupted capability. Each cell contained 40 runs, so zero observed successes still allows a nonzero probability of continuity.

![Figure](figures_v3/image6.png)

Figure 7. Uninterrupted 1,000-year continuity as a function of group size for 2, 6, 12, and 20 four-step specialties (assigned roles, slot-costed support, 200 runs per point with 95% Wilson intervals). Dashed lines show adult-only production under supported practice; horizontal dotted line marks 90% continuity.

Table 2. First tested group size reaching 90% uninterrupted 1,000-year continuity (four-step specialties, assigned roles, all skilled ages contributing, 200 runs per point). Coarse grid values are observed crossings, not exact cutoffs.

| Specialties | Without support | With support |
| --- | --- | --- |
| 2 | 18 | 14 |
| 4 | 44 | 28 |
| 6 | 66 | 42 |
| 8 | 88 | 56 |
| 10 | 110 | 90 |
| 12 | 132 | 108 |
| 16 | 176 | 144 |
| 20 | 260 | 180 |

For a tool with six complementary four-step specialties the observed 90% continuity crossing in the coarser population grid is at 66 people in unsupported groups and 42 in supported groups (58 and 42 in the earlier, finer grid). At 42 with support the observed continuity rate is 92.5%, with a 95% Wilson interval of 88.0%–95.4% (which includes 90%). If there are five steps per specialty (b∗ = 5) in the stress test, no simulated band of any tested size maintains capability without interruption. The curves describe a dependence on the number of distinct skills. They do not establish that prehistoric bands needed a minimum of 42 people.

To see how readily a crossing might move, I resampled whole seed histories 10,000 times, retaining each seed across the population grid. For six specialties with support, the first observed crossing occurred at 42 people in 9,249 resamples and at 54 in the remaining 751. For twenty specialties without support it occurred at 220 in 2,914 resamples and at 260 in 7,086. Resampling cannot tell us what happens at the intervening sizes we never tried.

## 5.6 The cost of a backup

A person with two skills has twelve ordinary practice attempts a year. If each skill takes five to keep current, she can maintain both with two attempts to spare. At eight apiece she is four short. I compared these two cases under the same rule for losing a skill when practice falls short. Each person in the comparison can reconsider which craft to learn.

Table 3. Uninterrupted capability in supported bands of 40 over 1,000 years. Figures are percentages of 100 paired histories per condition. The last column gives the change from allowing a second skill and its pointwise 95% paired bootstrap interval in percentage points.

| Upkeep per skill | One skill | Two skills | Difference (points) |
| --- | --- | --- | --- |
| 5 attempts | 91% | 100% | +9 (4 to 15) |
| 8 attempts | 91% | 75% | −16 (−27 to −6) |

The advantage of keeping a second skill fell by 25 percentage points (95% interval −34 to −17). I stipulated that a shortfall placed each skill at risk. What I wanted to find out was whether the band could still gain enough from having a second person available to compensate for the additional losses. In these two cases the answer changes. The comparison gives us no empirical estimate of the cost of keeping a craft current.

The choice of a forgetting rule matters. With modest upkeep and an independent 1% annual probability of losing each skill, continuity rose from 32% to 97% on allowing a backup. The one-skill worker in Table 3 has no such annual risk when she can meet upkeep. Nor need the arrangement that best preserves production yield the most output. At 25 people with support and no extra costs, a hypothetical 50% productivity premium for one-skill workers reversed the output ranking without changing what anyone learned.

## 6. Archaeological Repertoires and Distinguishing Mechanisms

## 6.1 What can the presence of a tool tell us?

Paige and Perreault (2024) code the manufacturing procedures in 64 archaeological-coded sequences spanning the Pleistocene and Holocene, including a Hawaiian adze reconstruction. When I take those procedures as presence-absence data, 46 of the 50 post-600 ka sequences fall on the solver's mathematical floor (b∗ = 2). Neither a fixed-margin Curveball shuffle (p = 0.930) nor a count-matched date shuffle (p = 0.505) provides evidence that the mean bottleneck is unusually low under its stated null. The problem with this form of evidence is that it identifies which procedures have been documented within an assemblage. It does not identify how many separate techniques a learner must acquire simultaneously to execute a new craft, so the procedure count alone cannot tell us if the hardest step in learning had become shorter.

## 6.2 Accessibility in reconstructed craft repertoires

To illustrate what happens if skills in organic crafts are carried over to other technologies, I applied the minimum-bottleneck solver to six craft repertoires reconstructed in the literature. These range from 2.6 Ma Oldowan flakes to 300 ka wooden spears from Schöningen, 71 ka heat-treated microliths from Pinnacle Point (Brown et al., 2009), 70 ka compound adhesives from Sibudu (Wadley et al., 2009), 70 ka MSA hafted spears and 64 ka Sibudu bows and arrows (Lombard & Haidle, 2012). The solver examines changes in sets of mastered components without requiring the steps of an individual craft to be performed in prerequisite order. It thus describes the structure of a reconstructed repertoire and does not give an estimate of actual trials needed by prehistoric learners.

![Figure](figures_v3/image7.png)

Figure 8. Accessibility in reconstructed Paleolithic craft repertoires. Panel A: minimum-bottleneck jump across six craft sets with no shared repertoire (nominal phases), stone and fire alone, and the full reconstructed organic repertoire. Panel B: sensitivity across all 512 equally weighted subsets of organic intermediates for the MSA bow-and-arrow set (holding stone and fire fixed), yielding a median bottleneck of 5 phases.

With only stone and fire skills shared, the 19-phase MSA bow and arrow's bottleneck falls from 19 to 14 phases (Figure 8). There are several organic intermediates, such as ochre kits known at 164 ka Pinnacle Point and 100 ka Blombos (Marean et al., 2007; Henshilwood et al., 2011), wooden shafts from Schöningen and cordage from ~41–52 ka Abri du Maras (Hardy et al., 2020). The latter two sites are treated strictly as proxies for the existence of perishable Pleistocene crafts under preservation bias, without positing local precursors to the South African MSA.

Including the entire organic repertoire reduces the bottleneck to 3 phases. Some intermediate components are of uncertain standalone utility, so an exhaustive ablation uses all 512 equally weighted organic subsets with stone and fire held constant. The median bottleneck for the bow and arrow is 5 phases (Figure 8B). These 512 subsets are for sensitivity analysis, and cannot be read as historical frequencies. Nor are operational phases equivalent to the five-option search steps. In these reconstructions, omitting perishable crafts from the repertoire increases the apparent learning leap involved in a composite tool.

How much of what she knows about making a net can a learner use in making a bowstring? In Figure 8 I varied the crafts available to her. I now give her access to all 13 intermediate crafts and vary how much she can carry from one to another. On completing an intermediate craft she retains each of its phases for use elsewhere with probability p. I draw once for each craft and phase. Once she has acquired a transferable skill she keeps it.

Across 1,000 paired draws the median bottleneck for the bow was 19, 10, 6, 4 and 3 phases at transfer probabilities of 0, 0.25, 0.50, 0.75 and 1. At 0.50 it ranged from 3 to 11. Requiring the learner to complete certain crafts before beginning others, including cordage before the bowstring, left the result unchanged in every paired comparison (Appendix B.9). This imposes an order on products. The order of operations within each product remains unspecified.

If a learner can ignore a newly available craft, adding it cannot make the easiest route harder. The question of archaeological interest is how far the difficulty falls and which skills make the difference. The three-phase result assumes complete transfer. We have little evidence with which to choose a transfer probability or decide whether two apparently similar operations demanded the same proficiency.

## 6.3 Evidence that could distinguish the mechanisms

How might we distinguish the contributions of population size, shared crafts, workshop persistence and early practice in archaeological and paleoanthropological data? Several kinds of evidence would bear on this.

Novice skill versus chronological age. At Upper Paleolithic Solvieux the spatial pattern of unskilled knapping refits around masters' hearths allows the practice of apprentices to be inferred (Grimm, 2000). Novices identified by their motor skills cannot automatically be identified as children or adolescents of a particular age.

The age at which juveniles could contribute. Fossil dental histology indicates a prolongation of childhood growth among Middle and Late Pleistocene Homo (Smith et al., 2010). The recent work on early Homo at Dmanisi, however, suggests a mosaic evolution of extended dental and somatic development before the appearance of Homo sapiens (Zollikofer et al., 2024). A test of the support for early practice therefore needs evidence of what juveniles do in the workshop, as well as their life-history timing.

Apparent interruptions in the record. In simulations of archaeological sampling on the South African coast (calibrated to 17 excavated sites), a continuous tradition with no actual loss gave rise to repeated apparent gaps of at least 5,000 years in 70% of the simulated archaeological records (RESULTS_p18.md). The apparent "flickering" of MSA technologies could thus reflect episodes of genuine loss or the sparse sampling of largely continuous traditions.

Recovery through contact with other bands. I have treated the bands as closed. At a seasonal gathering, a person who has failed repeatedly to make an adhesive might encounter somebody who knows how to make it. In such a case what appears locally to be a rediscovery may be an instance of transmission at a larger geographical scale.

## 7. Discussion

If the last person who knows how to make a bowstring dies on Tuesday and somebody else works out how to make one on Thursday, it would take an unusually well-timed visit to discover that the band had lost the craft. Yet we might be able to establish quite readily that the two makers had never met. Adding people to a band could have given the first maker somebody to teach. It could equally well have increased the chances of somebody working out how to make the string on Thursday.

Table 4. Conditions under which a band retains a craft or recovers it.

| Comparison | Finding | Qualification |
| --- | --- | --- |
| Population size | Larger groups more often retained a full set of specialists. | At a bottleneck of five, raising population changed individual prevalence little. |
| Age at provision | At the reference budget and wait the advantage was 74.5 points for equal offers and 18 for similar use. | With useful feedback, nearly all bands can succeed without support at low trial costs. |
| Choice of craft | With five-year-old counts, allowing a new choice raised continuity from 14.5% to 30%. | With current counts the figures were 88.5% and 94%. |
| Backup skills | The advantage of a second craft changed from +9 to −16 points. | The model specifies how inadequate upkeep leads to loss. |
| Transfer between crafts | The median bow bottleneck fell from 19 phases to 6 at half transfer and 3 at full transfer. | The phases and the transfer rule depend on the reconstruction. |

The value of providing for a child depends partly on what she would have been doing in the absence of provision. For a child who can identify her mistakes and try again tomorrow, the additional practice may be redundant. For another who has exhausted her practice budget and must wait several years for an opportunity to try again, the same provision may arrive too late. A model year has no calibrated equivalent in the time it took to learn a particular Paleolithic craft. The interval between attempts is as much an assumption as the number of attempts required.

The comparisons also leave out the work involved in finding out what other people know. The learner who consults a current count can act on a skill acquired moments before her turn. The learner consulting an old count cannot. It is quite possible that in a small community one learns of a shortage in the course of doing the work itself. The simulations give no indication of how often this happened. Nor does holding expected lifetime at 45.5 years hold the time available to teach constant. With ten years of juvenile life, the expected number of adult periods from birth falls to about 36.

## 8. Conclusion

Had we sampled the bands of 40 at a random date in the last 500 years, we would have found almost every one of them able to make the tool. Following the same bands through those years we would have seen three in five lose at least one of the crafts. What we are likely to conclude about the persistence of a technology depends as much on the question we put to the evidence as on the frequency with which we find the tool.

A child need learn no faster than an adult for the time at which she takes up a craft to matter. She may have more occasions to practice, be able to contribute while still a child or meet a practitioner who will have died by the time she is ten. Which of these opportunities she has depends on the organization of work in the band. In considering how a community kept a complicated technology, I would want to know how long a learner had to wait after a failed attempt and who was still there to help her when she tried again.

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

For a technology requiring M specialties, C(y) = 1 if and only if every specialty m in {1..M} is held by at least one eligible member before deaths in year y (in the original comparisons, either all living ages or those aged at least tau, with the adult cutoff at 10 under support and 0 without it). Otherwise C(y) is 0. Late availability is the mean of C(y) over y = 500..999, and uninterrupted continuity holds if min_{y=0..999} C(y) = 1. In Table 1 and the comparisons of starting ages I score production twice, first counting all holders and then only those aged at least ten, regardless of tau.

## B.8 Founders, assignment and the order of events

In the comparisons of founding skills and starting ages, all founders start at age ten. Under the original distribution, assigned and flexible one-skill founders divide the six crafts cyclically. Sequential and flexible six-skill founders hold all six. I also start everyone with one craft, either in a balanced distribution or with one holder of the first craft and the remaining founders distributed cyclically over the other five. The balanced distribution duplicates the original for the two one-skill arrangements.

Where forgetting applies I draw losses before teaching. I shuffle the order of the people in the band, allocate support from the available teaching slots where required and let each person work in turn. A flexible learner chooses among the least represented eligible crafts at the start of an episode, with random ties. The next learner can observe a skill just acquired. The fixed sequence instead takes the first eligible craft in a common order. I record coverage after learning and before mortality. Each death brings in a new learner. I assign incoming specialists a scarce craft using counts among the survivors, with ties settled at random.

In the exploratory comparisons in Table 3 a change of craft costs up to six remaining practice units. For h skills at a fee of f units each, annual loss risk per skill is zero if hf ≤ 12 and 0.25 × (1 − 12/(hf)) otherwise. I assess this risk against ordinary capacity before adding any bonus. I then deduct upkeep on the remaining skills from the time available for practice, including the bonus. In the separate 1% comparison each skill costs three units and loss occurs independently of the shortfall.

In a separate comparison of 500 paired histories I offer 3.9 extra attempts a year from birth or twelve from age ten. Learners use 29.10 and 29.21 attempts per birth respectively over cohorts with twenty years of potential observation. The difference in continuity is 16.8 points (11.6 to 22.0) across all ages and 2.0 (0.0 to 4.0) among holders aged ten or older. With twelve attempts offered at both ages the corresponding differences are 73.0 and 36.0 points. In a further 200 pairs with the full offers, 89% of bands retain all six crafts under early provision and 20% under later provision.

## B.9 Transfer and prerequisites

For each draw I fix a random number for every intermediate craft and phase and reuse it at all five transfer probabilities. At a proposed bottleneck I complete each eligible craft once and pool its transferable phases, iterating until no further craft qualifies. The ordered version requires a flake before an unstrung bow, a shaft before an arrow shaft, cordage before a bowstring and fire before adhesive. A hafted arrow requires a bladelet, adhesive, arrow shaft and bowstring. The final target requires the unstrung bow, bowstring and hafted arrow. These are illustrative restrictions. A separate search over states agreed in 40 checks.

## B.10 Practice, information and tutor contacts

A grant lasts from age s through s + 9. I spend bonus attempts before ordinary attempts. I debit only ordinary attempts against the episode budget. A failure in year y permits a new episode from year y + r, subject to the minimum age of ten. The matched early offer lies between zero and twelve attempts per year. The difference in mean bonus use between schedules was at most 0.56 attempts per birth across the 20 paired comparisons. The bootstrap conditions on the chosen offer. It does not include uncertainty from selecting it.

For a delayed count I use the band at the beginning of the specified earlier year. For a local count I use the learner’s position and the next seven positions, wrapping around the end of the list. The annual census precedes mortality. An additional count immediately after deaths includes the final mortality step. I retain possible founder links acquired through tutor contact during the successful episode, separately for each craft. A new holder can restore annual coverage without restoring a link.

In the component models I accumulate effort until a joint trial is affordable. The feedback rule selects one incorrect component at random after failure. The reward rule explores with probability 0.25 per component and otherwise chooses a setting with the highest estimated reward, breaking ties at random. In copying, an instruction gives the correct setting with probability 0.8 and a uniform draw otherwise. The resulting probability of a correct setting is 0.84. I vary effort per trial from five to thirty in steps of five and examine forty on separate seeds. The alternatives change the information available to the learner as well as the difficulty of the task.

## Appendix C. Data and replication

The code and simulation histories are in publication/theory on the explore/ecology-acquisition-theory branch of github.com/TreyModels/pinnacle-point-models. The replication guide in that directory identifies the files for each comparison. The archived designs distinguish the questions specified in advance from those suggested by the results.

## C.1 Simulation designs

The prospective designs cover 27,000 histories of individual learning, surplus and specialization in hidalgo_three_way and 28,800 validation histories with 4,800 calibration histories in three_way_v3. The latter supply the workshop comparisons. The empirical directory contains the analysis of 64 sequences from Paige and Perreault (2024) and the six reconstructed craft repertoires.

The exploratory designs in followups/previous and followups/bands contain 33,750 control histories and 22,200 histories at more closely spaced band sizes. The pooled production comparisons in followups/study use 47,920 histories. The files grid.csv and cost_summary.csv give the population and maintenance results, with paired intervals in paired.csv. I use the same histories for more than one question.

## C.2 Paired comparisons

The founding distributions, age schedules and transfer calculations are in followups/dec23. The founding design crosses five schedules, two band sizes, four learning arrangements and three founding distributions on 200 seeds. The transfer calculations use 1,000 draws at five probabilities under two orderings. I use 10,000 paired resamples for the age contrasts and population crossings and 20,000 for the additional contrasts from the pooling archive.

The followups/continuity directory contains 75,300 condition-by-seed records. These include 10,800 workshop controls, 400 histories with tutor contacts, 19,500 practice and information comparisons, 12,600 learning-rule comparisons and 32,000 histories varying budgets, waiting periods and ages. I treat these designs as exploratory. The 20,000 equal-offer and 12,000 matched-use records use different seeds. I resample paired histories 5,000 times for the grid intervals. Repeated reference conditions and shared seeds cannot be counted as additional independent observations.

## C.3 Verification and reproduction

From publication/theory run bash check_paper.sh in the Python 3.10 environment described in the replication guide. This verifies the archive manifests, runs the model tests, replays the founding distributions, age schedules and transfer calculations, and regenerates the six continuity suites. The reference inputs remain in place. The empirical directory gives the source, checksum and separate commands for the archaeological data.

From publication/theory/followups/continuity install the packages in requirements.txt under Python 3.10 and run bash replicate.sh. The script regenerates the six suites in a temporary directory and checks the individual records against the archive. The grid directory gives means and paired differences for all combinations. The GitHub Actions workflow runs the same comparison when the package changes on the theory branch.

For the six suites alone, run bash replicate.sh from followups/continuity. The GitHub Actions workflow executes this comparison when the package changes on the theory branch. The grid directory contains the group means, paired differences and pointwise intervals for Figure 6.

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
