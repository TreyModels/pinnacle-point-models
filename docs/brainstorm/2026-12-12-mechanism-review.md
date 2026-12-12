# What mechanism did we catch? A sceptical review of P7 to P19

12 December 2026. Read-only review. No code was run. No other file was changed.

## How to read this

- **Read in full:** the reruns file, the earlier review, the deep-think note, `earned.py`, `medium_tide.py`, `prov.py`, and the main loop of `prophet.py`. The body text of d'Errico, Meneganzin and Colagè (2026) and of d'Errico, Colagè, Straffon and Bender (2026). For Abad Espinoza (2026): the opening, all of section 5 (the evolutionary scenario) and a keyword pass over sections 2 to 4. I did not read its tables or sections 2 to 4 line by line.
- **Not read:** the code for P17, P18 and P19. It is not on this Mac. Everything I say about their mechanisms rests on the summaries I was given. For P20 I read the results file in full and searched the code for key lines. Treat those parts as a reading of a summary.
- **Other literature:** mostly abstracts and search summaries. Items cited from memory are marked [M]. Verify those before citing.
- I skimmed `tables.md` and the literature note. I did not check every table.

---

## 1. Short answers

**What do the results say?** Five things.

1. A tide calendar is worth very little food once it must earn it. At a one-day horizon, "repeat yesterday" gets nearly all of it.
2. Because the calendar is worth so little, nothing can select for it. Leaders, rites and offices then run on noise. That is why the institutional claims reversed.
3. Lore held in heads helps or hurts depending on one assumption. If a story is given a typed-in learning bonus, it helps (P8, P19). If it must compete for memory and attention, it hurts (P17). Neither sign is a finding yet.
4. A costly rite is not needed and does not survive. Contact between bands does the work (P19).
5. The dug record cannot show flickers at realistic sampling. It also cannot show their absence (P18).

**What mechanism did we catch?** Six, all known.

| Result | Mechanism in plain words | Known as | Key source |
|---|---|---|---|
| Reruns: calendar earns little | Information is only worth the decisions it changes, over the best cheap alternative. Tides change slowly from day to day, so yesterday is a good forecast | Value of information; persistence as a reference forecast | Howard 1966; Stephens 1989; Murphy 1992 |
| Reruns: institutions reverse | The skilled forecaster's edge (0.007) is smaller than the noise in standing (0.01) and the incumbency margin (0.02). Selection cannot see it | Weak selection swamped by noise; prestige without accuracy | Henrich and Gil-White 2001; Hong and Henrich 2021; Singh 2018 |
| P17: lore slows relighting | People who already hold paying knowledge have no spare attention to explore a returned problem | Competency trap; exploration against exploitation; stability against plasticity | Levitt and March 1988; March 1991; Mesoudi 2011 |
| P18: flickers from sampling | Sparse sampling makes a continuous practice look like it stops and restarts | Lazarus effect and Signor-Lipps effect; gap analysis | Signor and Lipps 1982; Marshall 1990; Perreault 2019 |
| P19: rite is decoration | A cost paid now for a benefit that comes later is dropped when neighbours copy the better fed. Contact alone keeps knowledge alive | Start-up problem of costly institutions; demographic models of cultural loss | Henrich 2004; Powell et al. 2009; Whitehead and Richerson 2009 |
| P20: a count lasts only with a second use | A fragile skill is forgotten unless something uses it often. A second, frequent use keeps it alive | Use it or lose it; shared-use maintenance. Reuse for a new problem is cultural exaptation | Henrich 2004; d'Errico and Colagè 2018, via the 2026 papers |

**Is anything new?** Not a new mechanism. Three things are new as applications, and worth keeping:

- The earned-pay-off audit itself. I found no agent-based model of tide knowledge, so there is no prior statement that a tide calendar loses to persistence at a daily horizon.
- The sign reversal in P17: true, useful lore slows the return of a lapsed skill. Derex et al. (2019) showed wrong theories narrowing search on the same device. Here it is right theories about other problems. That is a known mechanism in a place nobody had looked. It is post hoc and must be tested by manipulation.
- The P17 and P19 contrast, read with d'Errico's epistemic niche: knowledge held in heads competes for room; knowledge held in the world does not. This is my inference from the two results. No run has tested it.

**What does it mean for the theory?** The tide problem, as modelled, is too easy and pays too little to force anything. See sections 6 and 7.

---

## 2. The reruns (P7 to P16)

### 2.1 What the code does

`earned.py` fits the best five-number rule to ten years of tides, with the holder's moon-reading error included. It scores the rule on nine other years. Each tier takes the best method it can build. This is a fair test of the rule. The earlier pay-off (90% of an oracle) was not a test at all.

Result, as a share of a day's food at one hour inland: 0.008 at 3x against 0.034 typed in. At 4.5x, 0.040, which is below "repeat yesterday" (0.042).

### 2.2 The mechanism, and whether it is known

**Value of information.** A forecast is worth the gain from the decisions it changes. It cannot be worth more than a perfect forecast, and it should be measured against the best cheap alternative. In this model a perfect oracle earns only 0.038 at 3x. So the whole prize is under 4% of a day's food before any calendar is built. This is standard decision theory (Howard 1966) and standard behavioural ecology (Stephens 1989, abstract not opened; Stephens 1991, abstract read).

**Persistence as the reference forecast.** Forecasters measure skill against two naive methods: persistence (tomorrow equals today) and climatology (the long-run pattern for this date). Murphy (1992, abstract read) compares the two and their best mix. The textbook pattern is that persistence wins at short lead times and climatology wins at long ones [M]. A moon calendar is climatology for tides. The low shifts about 50 minutes a day and the range changes slowly, so at a one-day lead persistence is nearly unbeatable. The models tested the calendar at the one lead time where it must lose.

So "a calendar earns little over repeating yesterday" is a known result in form. It is new for tides and foragers only because nobody had modelled it.

**History agrees.** Pre-modern tide prediction used the moon's age plus one local constant (the "establishment of the port"). Bede described the daily lag and the local constant in 725 (search summary; Cartwright 1999 [M]). So a simple moon rule is all that sailors used for a thousand years. It was valued for planning ahead and for ports not in view, not for deciding about a shore one can watch.

### 2.3 Where this result is still an artefact

1. **The baseline gets free information.** In `prov.py`, "repeat yesterday" uses `tideok[i-1]` and `lowt[i-1]` on every day, whether or not anyone went to the shore. The band lives an hour inland. It is handed yesterday's low for free. "Watch the water" is also a free, instant report. A real inland band would know yesterday's tide only if someone walked there. After a storm or a neap week, persistence has no anchor. The moon can be seen from anywhere. That is the calendar's real advantage, and the model gives it away. So "the calendar loses to persistence" is biased against the calendar for inland people.
2. **No mixing.** A holder picks the single best method by its nine-year mean. A real forager would use the moon and yesterday together. Murphy's point is that the mix beats both.
3. **One-day decisions only** in P7 to P12. The one place a multi-day decision exists is camp choice in P13 to P15. That is where an effect survived.
4. **One sea, one weather draw, one currency.** Food is mean kilocalories. Protein, fat, variance and bad-year insurance are not counted. The inland rate that sets "3x" has no source.
5. **Search box.** The fitted rule sits at the edge of its box at 3x (earlier review, finding 12).

Direction of bias: items 1 to 3 understate the calendar. Item 4 could go either way. I would still bet the daily value is small. I would not bet on "less than persistence" for a band that cannot see the shore.

### 2.4 Why the institutions reversed

Standing in `prophet.py` is a running mean of pay-off plus noise with sd 0.01. A rival must beat the holder by `delta`. At 3x the full holder's edge is 0.007. So the signal is smaller than the noise and smaller than any `delta` of 0.02 or more. Leaders are then chosen by chance and kept by incumbency. Rites cost food and return none. "Wrong leader 80%" is this arithmetic. It is not a result about deference.

This is known. Selection cannot act on a difference smaller than the noise. Prestige follows cues of success, and those cues can detach from accuracy (Henrich and Gil-White 2001 [M]). Hong and Henrich (2021, abstract) model why divination persists although it does not work. Singh (2018, abstract) argues that shamanism is selected to look effective. Both say the same thing as the reruns: institutions of prediction do not need correct predictions.

That cuts against "number cults form around uncanny correct predictions". The literature says such cults do not need the predictions to be correct. The reruns say correct ones would not be noticed.

### 2.5 What survived, and why

- **P12, ten years of learning.** It survives for who forecasts, not for food. It is the waiting time to pick up four pieces, with prerequisites, at 10% a year. At 5% there is no threshold. The evolved window showed no effect. So it is fidelity times years, an input. Compare Mesoudi (2011) on learning time as the limit on cumulative culture.
- **P13, spring-tide timing of camp moves.** This is the multi-day decision. It is the calendar's proper niche. With the camp oracle removed it is 33% against 22%. Small, but real in the model.
- **P15, coast as refuge.** It survives as a shore effect. A second, independent food source lowers die-outs. The calendar adds little. This is risk buffering, and it is Marean's own refuge argument (Marean 2014, in-press copy seen in search only).
- **P10, fidelity.** Fidelity drives who holds the calendar (+0.81) but barely food (+0.28). What spreads is set by copying, not by value. That is close to Rogers' point that social learning need not raise fitness (Rogers 1988 [M]; Boyd and Richerson 1995 [M]).
- **P16.** The talk-to-counting gap was the assumed cut in reading error. The control that could fail did fail. Nothing about counting survives.

---

## 3. P17: "the question outlives the answer"

From the summary only.

### 3.1 What happened

After a 100-year break, bands with their own stories took 5.0 years to relight the tide rule. Bands with none took 2.5. Scrambled stories, 3.2. No shore story lasted 50 years. True lore about rain and fish did last, and kept attention full (0.08 free slots per adult against 0.28). Easier story-keeping made it worse. Solving one problem slowed the next.

### 3.2 Which mechanism is it?

I went through the candidates.

| Candidate | Fits? | Why |
|---|---|---|
| **Competency trap / exploitation lock-in** | **Yes, best fit** | Doing well with what you know leaves no time to try what you do not. Levitt and March (1988); March (1991); Levinthal and March (1993). Search summaries only |
| **Opportunity cost of retained knowledge** | Yes, same thing in other words | Mesoudi (2011): the cost of acquiring accumulated culture crowds out innovation. Lehmann et al. (2011): a finite number of traits per head. Smolla and Akçay note most models have no such trade-off |
| **Stability against plasticity** | Yes, as an analogy | A learner that protects old knowledge loses the ability to learn new things. Recent machine-learning work calls this loss of plasticity (Dohare et al. 2024 [M]) |
| Rational inattention | Partly | Attention is scarce and goes where it pays (Simon 1971 [M]; Sims 2003 [M]) |
| Derex's theory-narrowing | No | There, wrong theories about the same device narrowed search. Here, right lore about other problems fills the room |
| Einstellung, functional fixedness | No | Those need the old solution to be triggered by the new problem (Luchins 1942; Bilalić et al. 2008). Here the old knowledge is about different problems |
| Kamin blocking, cue competition | No | Blocking needs an old cue that already predicts the same outcome. Nothing predicted the shore after the break |
| Proactive or catastrophic interference | No | Those are about similar items overwriting each other. This is a capacity limit |
| Latent inhibition | No | No shore story survived to mark the moon as irrelevant |
| Cultural attractor | No | Nothing is transformed towards a preferred form |

So the mechanism is attentional crowding: an opportunity cost of holding knowledge that still pays. It is well known in organisation theory and present, less prominently, in cultural evolution.

Test B (solving one problem slows the next) is the same mechanism. The first solution takes a slot.

### 3.3 Is it a finding or an assumption?

Mostly an assumption, for four reasons.

1. **Stories compete for a memory of six and attention of four.** Crowding is then close to guaranteed whenever lore survives. The finding is only that the pointer benefit was smaller than the crowding cost.
2. **Search is easy.** From nothing, the rule is found in 1 to 3 years. A pointer cannot save much of 2.5 years. The pointer's value grows with search difficulty, and search difficulty was typed in.
3. **Slots are not priced.** If an agent could drop a low-value pair when a high-value problem returns, crowding would fade. I do not know whether the model allows that. If it does not, the result says "fixed slots are fixed".
4. **The diagnostic is post hoc.** Free slots were not manipulated. A direct test holds free slots equal across arms and sees whether the gap closes.

One thing in P17 I do take as informative: even scrambled stories slowed relighting (3.2 against 2.5). Any lore costs room. True lore costs more because it is kept.

### 3.4 The bigger implication, which the summary understates

Relighting took 2.5 to 5 years in every arm. An archaeological gap is thousands of years. If a lapsed skill comes back within five years of the need returning, then lost knowledge cannot explain a long gap. Only absent need can. On the model's own numbers, flickers would track ecology and sea level, not teaching. That fits Brown et al. (2012) and the risk-based account of toolkits (Collard et al. 2013 [M]).

This holds only if search is really that easy. Ethnography leans that way: Meriam children are limited by strength more than by knowledge (Bliege Bird and Bird 2002, summary in the deep-think note).

---

## 4. P19 and the contrast with P17

From the summary only.

- **Contact alone keeps the forecast alive across 40 bands.** This is the demographic model of cultural loss, run in reverse (Henrich 2004; Powell et al. 2009; Kline and Boyd 2010; all [M] for content, well known). It is also a rescue effect between linked groups (Premo and Kuhn 2010 [M]). The threshold of 10 to 20 bands is an effective-population threshold. The critiques of that literature apply here too (Vaesen et al. 2016).
- **The rite dies before it pays.** It costs food now. The benefit comes only after someone knows a rule. Neighbours copy the better fed. So pay-off-biased copying removes it in 25 to 270 years. This is the standard problem of a costly trait with a delayed group benefit.
- **A rite that cannot die freezes a wrong rule in 65% of worlds.** Conformity holds errors as well as truths. Known: Whitehead and Richerson (2009) [M] show conformist learning can trap groups when the world changes.
- **Secret never beats open.** Same reason as the reruns: nothing to protect until the forecast exists.

**The contrast.** In P19 a story helps. In P17 a story hurts. The difference is one line in each model. In P19 a learner whose story names a rule learns five times faster (0.50 against 0.10 a year), and the story takes no room. In P17 the story has no bonus and takes room. P8 was the same as P19 (`1 + 5L`). So:

- Every positive lore effect in this project is a typed-in learning multiplier coming back out.
- The one negative lore effect is a typed-in capacity limit coming back out.

The sign of "does lore help" is not yet a result. What the pair of models does show is the size of the stake: lore helps when the pointer is worth more than the room it takes. That is a clean, testable statement. It needs a model where the bonus is earned (the story shortens a real search) and the cost is priced (slots can be traded).

One P19 result is not typed in and is worth keeping: **the story travels without trust and without the rite.** A story with no rite gave the whole gain. That points away from cults and towards cheap, portable content.

---

## 4b. P20: the invention of counting

I read `RESULTS_p20.md` in full and searched `p20.py` for the key lines. I did not read the code line by line. The run is partial (567 of 1,040 worlds).

### What happened

- A stable count beyond three lasts only where tides share a cycle with something else: shared 22 of 22, tides-only 1 of 22, decoupled 0 of 22.
- Remove one route (a woman counting a few days from a moon shape to her next bleeding) and the shared world falls to 1 of 26. The whole effect is that route.
- Once a count exists, a second problem is solved in about 30 years. In the decoupled world, never.
- A moon sign is always found first. Signs earn 0.055 of a perfect forecaster's gain. Counts earn 0.07.
- Nutrition does not matter. The cult result is typed in.

### The mechanism

**Use it or lose it, with pooled use.** In the model a counting part is forgotten when it is not needed (`f_unused`). The tide alone does not use it often enough. A second, frequent use keeps it above the forgetting line. The count is then on hand for the tide.

This is known in general form:

- Unpractised skills are lost. That is the core of Henrich (2004) and goes back to Rivers (1912) on the loss of useful arts [M].
- Frequent use protects a cultural item. Words used often change most slowly (Pagel, Atkinson and Meade 2007 [M]).
- Tools with many uses persist. This is ordinary in technology studies.

**Is it exaptation in the d'Errico sense?** Only half. Their "cultural exaptation" is about origin: a practice made for one purpose is turned to a new one, in sequence (cut marks, then patterns, then unit marks). P20 rule 1 is about survival: two uses at the same time keep one part alive. I would call it shared-use maintenance. P20 rule 2 (the count is then applied to a second problem) is exaptation proper.

**How it fits with P17.** P17 found that solving one problem slows the next. P20 finds that it speeds the next. The difference is whether the two problems share a part. In P17 they share only attention, so they compete. In P20 they share the count, so they help. That is a tidy rule and it is worth testing directly: reuse helps when solutions share a component; it hurts when they share only capacity. It is also what d'Errico's sequence assumes without saying so.

### Why the result is still an artefact

1. **The menses route is not biology.** In the model each woman's cycle is drawn near 29.5 days and her offset from the moon never drifts. A real cycle that differs from the lunar month by one day drifts one day a month. Within a few months "four days after the half moon" is wrong. Only a count from her own last onset works, and that is a count to about 28, not a short one.
2. **Cycles do not lock to the moon.** The evidence is mixed and weak. One small long-term study (22 women) found intermittent synchrony in cycles longer than 27 days, lost with age and night light (Helfrich-Förster et al. 2021, press summary). A very large app data set found onset equally likely on any lunar day; it was not peer reviewed (search summary). Older studies point both ways. No one has shown a stable lock.
3. **Forager women menstruate rarely.** With natural fertility, most adult years are spent pregnant or nursing. Strassmann's Dogon work puts lifetime menses near 100, against about 400 in industrial societies [M]. "Used every month by many women" is a modern picture.
4. **The control is confounded.** The decoupled world's second cycle has no visible sign and needs a 23-count from an unseen anchor. So "not shared" and "longer and invisible" change together. The decoupled result may only say that long counts from nothing are hard.
5. **Forgetting rate.** The result needs `f_unused` high enough that the tide alone cannot keep a count. That number is typed in. The sweeps move tides-only from 0 to 0.45, so it matters.

### Is the menstrual and lunar tally idea defensible?

As evidence, no. As a hypothesis, only in a narrower form.

- **Marshack's lunar readings** were criticised early as pattern-finding without a test. d'Errico's 1989 critique called Palaeolithic lunar calendars "a case of wishful thinking" [M for the paper; the search confirmed only the reply exchange in *Current Anthropology*]. Later summaries of the Ishango reading say the same (search summary).
- **The Border Cave (Lebombo) fibula** has 29 notches. In d'Errico's own analysis (shown in the 2026 paper, figure 4) the notches were cut with different tools, so they were added over time. That shows a running tally. It does not show what was tallied. Twenty-nine is suggestive and nothing more. The 2026 paper places it at 44 to 42 ka, as stage three of five.
- **The menstrual reading** adds a second untested step to an untested first one.

The defensible core is different: **counting moons to a birth.** It is a count of nine or ten, on a unit everyone can see, with high stakes, and it needs no lock between body and moon. The model already has it (problem P). The ablation I would ask for: drop the menses route, keep the moon-count to birth, and fix the control so the decoupled cycle has a visible sign. If the count survives on births alone, there is a result. If not, P20 has none.

Note also what rule 5 says. Counting adds 0.015 of a perfect forecaster's gain over reading the moon's shape. That matches the reruns. Whatever kept counting alive, it was not food from tides.

---

## 5. P18: dig bias

From the summary only.

### 5.1 The mechanism

A practice that never stops is sampled by a few dated layers. Some layers miss it by chance. The record then shows stops and restarts. Palaeontology has names for each part of this:

- **Lazarus effect:** a taxon vanishes from the record and comes back, because of gaps in sampling (Flessa and Jablonski 1983; Jablonski 1986 [M]). This is the exact name for a false flicker.
- **Signor-Lipps effect:** first and last appearances are pulled inwards by sparse sampling (Signor and Lipps 1982 [M]).
- **Gap analysis:** Marshall (1990) [M] and Strauss and Sadler (1989) [M] give confidence intervals on a range from the sizes of the gaps inside it.
- **Sadler effect:** the longer the span, the more hiatuses it hides (Sadler 1981; search summary).
- **Taphonomic loss:** older deposits are rarer (Surovell and Brantingham 2007; Surovell et al. 2009; search summary).

In archaeology the same logic is used by Perreault (2019, reviews only), by Key, Roberts and Jarić (2021, press summary) for first appearances of stone tools, and in plain words by Brown et al. (2012), who said a small sample of sites best explains the flicker.

So P18 is a known mechanism. Its contribution is a number for this case: at realistic layer counts, 70% of continuous histories show two or more long gaps.

### 5.2 Limits

- The verdict hangs on layers per site. At about 100 layers the false-flicker rate falls to 17%. So the right statement is "most current sequences are too thin", not "flickers are false".
- It shows the record cannot reject continuity. It does not show continuity.
- d'Errico et al. (2026, JRAI) answer this directly. They accept that part of the pattern is visibility. They then list absences they call robust: no engravings in the well-dug North African MSA; no shaped ostrich eggshell beads in North Africa until the Holocene; almost no bone tools in the Horn; no shell beads at Panga ya Saidi before about 60 ka although later layers are rich in them. They also note engravings on ostrich eggshell at three South African sites between 66 and 58 ka that then disappear.
- These are mostly gaps in **space** (a mosaic), not stops and restarts in time at one place. P18 tested the second. The mosaic is the pattern Scerri and Will (2023, abstract) also report.
- Site gaps on this coast often have a dull cause. Shellfish appear at PP13B when the sea is within carrying distance, about 5 to 10 km (Marean et al. 2007, search summary). When the coast moves out, the shells stop. That is need, not knowledge.

### 5.3 What to do with P18

Turn it into the test the d'Errico group's "robust absence" claim needs. For each claimed absence: take the find rate per cubic metre in layers where the item occurs, and ask how likely zero finds are in the volume dug where it does not. Panga ya Saidi is the cleanest case: one site, one team, rich above, empty below. If zero is unlikely there (say p below 0.05 after allowing for preservation), that absence is real and P18's verdict does not cover it.

---

## 6. The three papers at the centre

### 6.1 What each says

**d'Errico, Meneganzin and Colagè (2026), Phil. Trans. R. Soc. B 381: 20240448.** Body read in full.

- Collective intelligence grew out of epistemic niche construction: people change the informational character of their surroundings.
- Five criteria: (1) a real change to the informational profile; (2) it persists; (3) many agents can use it; (4) it feeds back on evolution, by any inheritance channel; (5) it supports coordination across people and time.
- Three domains: structured space, the culturalised body, and devices that store coded information.
- The paper says it moves the weight away from high-fidelity transmission and towards graded ways a structured environment scaffolds action. It says shared tools are usually suboptimal for any one user, and that offloading works only when a cognitive base is already there.
- Epistemic functions were first laid over other functions ("cultural exaptation"). Number notation is given as five such steps: butchery cut marks from 2.6 Ma; deliberate patterns (Trinil, Bilzingsleben); unit marks made in one session (Les Pradelles); marks added over time (Border Cave, 44 to 42 ka); multi-variable codes (40 to 38 ka); then number symbols.
- Spread over the globe is not matched by signs of the niche. Intensification needs "contextual thresholds": ecology, density, contact between groups, tipping points.
- It makes no formal predictions.

**d'Errico, Colagè, Straffon and Bender (2026), Journal of the Royal Anthropological Institute, doi 10.1111/1467-9655.70189.** Body read in full. This is the venue the literature note could not find.

- A survey of pigments, ornaments, engravings, cave use and burials across Homo.
- Symbolic practices "appeared and reappeared" at different times and places in different populations, Neanderthals included. Several independent origins, not one.
- The pattern in Africa is asynchronous and mosaic. Some absences are sampling. Some are robust (listed in 5.2).
- Drivers are social and cultural. No new anatomy or cognition is needed. Culture exapts what is already there.
- First archaeological evidence is not first invention. Most media do not survive.

**Abad Espinoza (2026), BioSystems 267: 105891.** Opening and section 5 read in full; sections 2 to 4 searched.

- A review of primate meat-eating with a five-stage scenario: small-prey ambush and stick tools in the last common ancestor; cooperative hunting and sharing at a chimpanzee level; scavenging of large carcasses with stone tools in the Pliocene; full membership of the carnivore guild with *Homo erectus* and later; ritual and cosmology around animals last.
- Capacities placed early: opportunistic and ambush predation, tool-assisted hunting, some cooperation and sharing. Placed with scavenging and early *Homo*: finding carcasses from circling vultures and carnivore calls; group confrontation of predators; causal reasoning; and, by the author's suggestion, language and endurance running by *Homo erectus*. Communal hunting of large game by about 400,000 years ago.
- Its emphasis is embodiment and "interspecies intimacy". It reports no data and makes no predictions. As a scenario it is hard to test. I would use it as a list of what was already in place, not as a theory.

### 6.2 What they mean for our results

**The carnivore baseline removes the novelty of the tide problem.** A scavenger who walks towards circling vultures is acting on a sign of a thing not in view. A tracker reads an absent animal from spoor. Both are acting now for a result later and elsewhere. If these are in place by early *Homo*, more than a million years before Pinnacle Point, then "tides force teaching about absent things" cannot be the first such forcing. The theory must say what tides add. Three candidates:

- **A cycle.** The link repeats on a fixed period. Carcasses do not.
- **A sign with no physical trail.** Vultures are above the carcass. Spoor leads to the animal. The moon is not near the sea.
- **A measured delay.** "Two days after full moon."

But the first two are within reach of plain cue learning: the moon's shape is visible and repeats twice a month. P17's agents find it in 1 to 3 years with no teaching. And the third needs counting only when the moon cannot be seen. The moon is a clock in the sky. So the baseline makes the tide problem look easy, and the models agree.

**The epistemic niche view says our frame puts knowledge in the wrong place.** All of P7 to P20 hold knowledge in heads and pass it by teaching. The 2026 paper says to look at what is persistent, public and usable for coordination. On the shore that means:

- the shell midden, which tells any arrival "people ate here";
- paths and camp sites;
- tide lines on rock;
- and the moon, a ready-made public clock that nobody built. It meets criteria 2, 3 and 5 for free. It fails criterion 1, since nobody altered it. What people construct is the convention attached to it.

In P17 no shore story lasted 50 years. A midden lasts thousands. Our models have no midden.

**P17 plus the niche paper gives one sharp idea.** Knowledge in heads competes for room. Knowledge in the world does not. That is the paper's claim about offloading, stated as a mechanism our model can test. If external traces relight the tide rule without the crowding cost, the niche view beats the lore view inside our own model. This is a hypothesis. No run supports it yet.

**Criterion 5 says we measured the wrong pay-off.** The calendar was paid for forecasting. The niche view says shared time-reckoning pays through coordination: many people at the same place on the same day without sending a message. A moon date can be worth a lot for that even when its forecast value is nil. Ethnography gives one direct case: a message stick sent at new moon to bring a group to a river crossing at full moon for a ceremony (Mathews 1897, via a search summary of a cultural-astronomy review). Thin, but it is the right kind of use.

**The notation sequence has a timing problem for the tide theory.** In the 2026 scheme the first unit-by-unit marks are at Les Pradelles, a Neanderthal site, and the first marks added over time are at Border Cave at 44 to 42 ka. Shellfish at Pinnacle Point are at 164 ka. That is a gap of about 100,000 years, and the first step is not coastal and not *sapiens*. Neanderthals also ate shellfish (Bajondillo, about 150 ka, per the deep-think note). The record as these authors read it does not link tides to tallies.

**The JRAI paper cuts both ways on flickers.** It supports "appear and reappear". It also says the cause is social and regional, not a teaching bottleneck, and it treats first evidence as a floor on invention. It does not support a single seeding event.

### 6.3 Is our modelling frame the right one?

Partly, and mostly not for the question that matters.

| Frame element | Verdict | Why |
|---|---|---|
| Calendar with a food pay-off | Right as an audit, wrong as the main test | It showed the forecast is worth little. But the niche view says the value is coordination, and mean kilocalories miss insurance and fat |
| Stories as pairings in attention slots | Too narrow | It makes all knowledge internal and rival. The papers say the important stores are external and shared |
| A single hard problem that forces teaching | Undercut by the carnivore baseline | The capacity to act on absent things is old. The tide problem is easy for it |
| Cults and rites as carriers | Not supported | P19: decoration. Hong and Henrich: no need for accuracy |
| Dig-bias null | Right, wrong target | Test absences conditioned on effort, and in space, not just gaps in time |

---

## 7. What this means for the theory

### 7.1 Weakened

| Claim | Status | Evidence |
|---|---|---|
| Tides and shellfish are a new kind of problem that forces teaching about absent things | **Weak** | Daily calendar worth about nothing over persistence. Found alone in 1 to 3 years in P17. Carnivore baseline puts absent-thing inference far earlier |
| Words or lore give a ratchet that raises the floor | **Unresolved, assumption-driven** | Helps only with a typed-in bonus. Hurts when it must take room |
| Solving one problem speeds the next | **Failed** in the one test (P17 B), for the same crowding reason | |
| Flickers show instability of skill | **Weak** | Sampling makes them (P18). Fast relighting means long gaps need absent need, not lost skill |
| A Galileo figure had to invent counting past three | **No support** | P16 gap was typed in. The moon is a visible clock; in P20 a moon sign is always found first and a count adds almost no food. P20's count survives only through moon-locked menses, which biology does not support. Earliest tallies are 100,000 years later and not coastal |
| Tally sticks as lunar or menstrual tallies | **Not defensible as evidence** | Section 4b. A moon count to birth is the form worth testing |
| Number cults around correct predictions | **No support** | P19 kill rule triggered. Rites die or freeze errors. Literature: such cults do not need accuracy |
| Shellfish nutrition as scaffold | **Not tested** | Only kilocalories are modelled |

### 7.2 Survives

- **A collective brain through contact.** P19: 10 to 20 linked bands keep a forecast with no cult. This is Henrich and Powell, not new, and it inherits their critics.
- **The coast as a refuge.** P15. A shore effect, not a calendar effect.
- **Planning days ahead.** P13. The one place the calendar earns something.
- **Portable content beats institutions.** P19: the story alone carries the gain.
- **A long learning period matters for who knows**, though not yet for food, and not in the evolved-window test.
- **Reuse across problems, when they share a part.** P20 rule 2, with the caveat that its control is confounded. This is the one result that speaks to a ratchet, and it is d'Errico's exaptation.

### 7.3 The strongest version now

> People near a rich, predictable but intermittent shore did not face a hard forecasting problem. They faced a scheduling and meeting problem. The moon gave them a free public clock. What they built on it was convention: when to move camp, when to meet. That convention, with middens, paths and later marks, is an epistemic niche. It holds knowledge outside heads, so it does not crowd out other learning and it outlasts breaks. The ratchet is in contact between bands and in what persists in the world, not in teaching fidelity, lore or cults. Counting came later and from elsewhere, by exaptation.

This version drops the Galileo figure, the cult and "teaching about absent things" as the trigger. It keeps the coast, the moon, the collective brain and instability. It is closer to d'Errico than to the starting theory. It also has a named null: bands that share no convention do just as well because the tide itself draws them to the same place on the same days.

### 7.4 Results that are still artefacts of an assumption

1. "Calendar earns less than repeat yesterday": the baseline is given yesterday's tide for free from an hour inland.
2. All "lore helps" results (P8, P19 M2): a typed-in learning multiplier.
3. "Lore hurts" (P17): fixed, unpriced slots, and easy search.
4. "Wrong leader" and "entrenched" shares: the ratio of `delta` and noise to the calendar's edge.
5. P12 threshold: copy rate times years, at one copy rate.
6. P14 "one person per band": gone once camp choice loses its oracle; also sits on `q_shore` at break-even.
7. P18 verdict: layers per site.
8. P19 thresholds (10 or 20 bands): contact rate and band size as typed.
9. P20 rule 1: menses locked to the moon with no drift. P20 rule 2: the control cycle is both unshared and invisible. P20 rule 4: cult effects typed in.
10. Every food figure: the unsourced inland rate behind "3x".

---

## 8. The test I would run

One empirical test first, because it asks whether the problem existed. Then one model test that puts the three papers to work.

### 8.1 Empirical: did people aim for spring tides, and more so when the shore was far?

**Question.** When the coast was several kilometres away, did shellfish gatherers arrive on spring-tide days more often than chance?

**Why this one.** Every model here assumes a scheduling problem. Nobody has shown that MSA people solved one. If they camped on the shore and looked, there was nothing to forecast. If they came from inland on the right days, there was. The answer is in the shells.

**Mechanism isolated.** Timing of visits against the fortnightly tide, separated from what could be reached. Use a mid-shore species that can be gathered on most days. Then the tide does not force the timing. Only the gatherer's plan does. (The deep-think note saw this. I am making it the main test.)

**Method.**

1. *Cheap first pass, from published tables.* For each dated layer at PP13B, PP5-6, Blombos and Klasies: the share of shellfish that live only at the lowest shore levels, against distance to the coast at that date from the paleoscape model (Fisher et al. 2010). Fix each species' shore level from marine ecology before looking at the counts. This pass is confounded by transport: far from the shore people carry home only the best items. So it can suggest, not settle.
2. *The real test.* Read fortnightly growth bands at the shell edge to get the tide phase at death. This has been done to the nearest fortnightly cycle in a clam (*Saxidomus*) and proposed for a topshell (*Phorcus*) (search summaries). Whether it works in *Perna perna* or the local limpets is unknown. Ask a shell specialist and run modern shells of known collection date as a blind trial first.

**The null that can fail.** Visits are blind to the tide phase. Then deaths fall on spring days at the calendar rate. On this coast good low tides come on about 10 days a month (De Vynck et al. 2016, abstract), so roughly one third.

**Pass and fail, fixed now.**

| Result in layers where the coast was 5 km or more away, 60 or more readable shells | Verdict |
|---|---|
| 70% or more died in the spring phase, lower confidence bound above 50% | **Scheduling is real.** The problem existed |
| Within 10 points of the calendar rate | **No scheduling.** Visits were blind or people simply camped there |
| Spring share is high near the coast and no higher far from it | **Looking, not forecasting.** The tide drew whoever was nearby |
| The method fails the blind trial on modern shells | **Not testable this way.** Say so |

**What would change Trey's mind.** A flat result. If shells from far-coast layers died at all tide phases, the tide calendar was not a pressure on anyone, and the project should stop treating it as the trigger.

**What a pass would not show.** It would not show teaching, words or counting. A moon-shape habit could do it. A pass keeps the theory alive. It does not confirm it.

### 8.2 Model: a carnivore-baseline null against a constructed niche

**Question.** Is there any realistic setting where shared, external scaffolds beat what a wordless, sign-reading forager already does?

**Agents start with the carnivore baseline, and no more.** They learn that one visible thing predicts a hidden good later (vultures and carcass; moon shape and shore). They follow others. They have no words, no count, no teaching. This is the null. On present results it captures all of the calendar's daily value.

**Three fixes to the world first.**

1. Yesterday's tide is known only to those who went.
2. Decisions have a lead time, swept from 1 to 14 days (a foraging trip, a camp move, a meeting).
3. Two or more bands gain from being at the shore on the same day (shared defence of the patch, mates, exchange). The size of that gain is swept from zero.

**Arms.**

| Arm | What is added |
|---|---|
| Baseline | Nothing |
| In-head lore | Stories with no bonus, taking attention, as in P17 |
| External trace | Middens and camp marks that persist, are seen by any arrival, and take no attention slot |
| Decoy trace | Same number and lifespan of traces, placed at random. The main null for the niche arm |
| Moon convention | Bands can adopt "meet at the shore on a named moon day". Costs nothing to hold |
| Scrambled moon | Same convention keyed to a decoy 28-day cycle that drifts off the tide |

**Nulls that can fail.**

- For the niche: decoy traces do as well as real ones.
- For coordination: with no convention, bands meet just as often, because spring tides pull everyone to the shore on the same days anyway.
- For the whole theory: the baseline arm matches the best arm at every lead time and distance that the paleoscape model allows for 164 ka.

**Pass and fail, fixed now.**

| Result | Verdict |
|---|---|
| External trace relights after a 100-year break in half the time of baseline or less, and decoy trace does not | Niche beats lore. The d'Errico view is supported inside our model |
| External trace no faster than decoy | Traces are stimulus enhancement only. No support |
| Moon convention gives twice the shared-presence days of baseline or more, and the scrambled moon does not | Coordination is the calendar's value |
| Baseline within 25% of the best arm everywhere realistic | **The tide problem needed nothing new.** Drop it as the trigger |
| Gains appear only when the meeting gain or search difficulty is set high | Report as depending on that number. Go and find it in ethnography |

**Rules.** No arm gets a learning multiplier. Slots can be traded by pay-off, so crowding is priced. Publish the list of what agents were given. Pass every arm through the P18 dig filter and say whether a digger could tell them apart.

**What would change my mind.** If in-head lore beats external traces once slots are priced and search is hard, then P17's crowding was an artefact and the starting theory's lore ratchet is back in play.

### 8.3 Two smaller tests worth the time

1. **Effort-conditioned absence** (section 5.3) on the d'Errico list, starting with Panga ya Saidi beads. One week of work from published volumes and counts. It tells us whether there are any real gaps to explain.
2. **A break experiment with people** (deep-think section 7, item 2), with one added arm: an external trace against a told story, and a filled-attention condition against an empty one. It measures the two numbers the models turn on: how hard the search is, and how much room lore takes.

---

## 9. What I could not check

- The P17 to P19 code. Those three mechanism readings rest on summaries. P20: results file read, code only searched.
- Whether P17 slots can be re-allocated by pay-off. Section 3.3 depends on it.
- Stephens (1989), Murphy (1992), Levitt and March (1988), Derex et al. (2019), Hong and Henrich (2021), Singh (2018), Minc (1986), Scerri and Will (2023), Jerardino and Marean (2010), Fisher et al. (2010): abstracts or search summaries only.
- Items marked [M] are from memory.
- Species shore levels for the Cape taxa. I did not confirm which species at PP13B are spring-low only. The search gave *Donax serra* and *Perna perna* as dominant at PP13B and *Turbo sarmaticus* at Blombos.
- Whether fortnightly growth bands can be read in *Perna* or Cape limpets.
- Minc (1986) looks like the closest prior work on ritual as a store for rarely needed survival knowledge. I saw only the abstract. It should be read before any claim that "no one has modelled ritual preserving technical knowledge".
- Kelly (2024) on message sticks: not found in my search.
- Abad Espinoza sections 2 to 4 and the tables.

---

## References

**The three central papers**

- d'Errico F., Meneganzin A., Colagè I. 2026. Scaffolding minds: human collective intelligence through space, body and material symbols. *Phil. Trans. R. Soc. B* 381: 20240448. https://doi.org/10.1098/rstb.2024.0448
- d'Errico F., Colagè I., Straffon L. M., Bender A. 2026. The emergence and complexification of symbolic practices in the *Homo* lineage: an archaeological and cognitive perspective. *Journal of the Royal Anthropological Institute*. https://doi.org/10.1111/1467-9655.70189
- Abad Espinoza L. G. 2026. The behavioural and socio-cognitive implications of the evolution of the primate predatory pattern: an embodied and integrative theory of human carnivory. *BioSystems* 267: 105891. https://doi.org/10.1016/j.biosystems.2026.105891

**Value of information and forecasting**

- Howard R. A. 1966. Information value theory. *IEEE Trans. Systems Science and Cybernetics* 2: 22 to 26. [M] https://doi.org/10.1109/TSSC.1966.300074
- Stephens D. W. 1989. Variance and the value of information. *American Naturalist* 134: 128 to 140. https://doi.org/10.1086/284969
- Stephens D. W. 1991. Change, regularity, and value in the evolution of animal learning. *Behavioral Ecology* 2: 77 to 89. https://doi.org/10.1093/beheco/2.1.77
- Murphy A. H. 1992. Climatology, persistence, and their linear combination as standards of reference in skill scores. *Weather and Forecasting* 7: 692 to 698. https://doi.org/10.1175/1520-0434(1992)007%3C0692:CPATLC%3E2.0.CO;2
- Cartwright D. E. 1999. *Tides: A Scientific History*. Cambridge University Press. [M]
- Bede, *The Reckoning of Time* (725), trans. F. Wallis. Overview: https://en.wikipedia.org/wiki/The_Reckoning_of_Time

**Social learning, prestige and prediction without accuracy**

- Rogers A. R. 1988. Does biology constrain culture? *American Anthropologist* 90: 819 to 831. [M] https://doi.org/10.1525/aa.1988.90.4.02a00030
- Boyd R., Richerson P. J. 1995. Why does culture increase human adaptability? *Ethology and Sociobiology* 16: 125 to 143. [M] https://doi.org/10.1016/0162-3095(94)00082-I
- Henrich J., Gil-White F. J. 2001. The evolution of prestige. *Evolution and Human Behavior* 22: 165 to 196. [M] https://doi.org/10.1016/S1090-5138(00)00071-4
- Hong Z., Henrich J. 2021. The cultural evolution of epistemic practices: the case of divination. *Human Nature* 32: 622 to 651. https://doi.org/10.1007/s12110-021-09408-6
- Singh M. 2018. The cultural evolution of shamanism. *Behavioral and Brain Sciences* 41: e66. https://doi.org/10.1017/S0140525X17001893
- Whitehead H., Richerson P. J. 2009. The evolution of conformist social learning can cause population collapse in realistically variable environments. *Evolution and Human Behavior* 30: 261 to 273. [M] https://doi.org/10.1016/j.evolhumbehav.2009.02.003

**Crowding, lock-in and fixation**

- Levitt B., March J. G. 1988. Organizational learning. *Annual Review of Sociology* 14: 319 to 340. https://doi.org/10.1146/annurev.so.14.080188.001535
- March J. G. 1991. Exploration and exploitation in organizational learning. *Organization Science* 2: 71 to 87. [M] https://doi.org/10.1287/orsc.2.1.71
- Levinthal D. A., March J. G. 1993. The myopia of learning. *Strategic Management Journal* 14: 95 to 112. https://doi.org/10.1002/smj.4250141009
- Mesoudi A. 2011. Variable cultural acquisition costs constrain cumulative cultural evolution. *PLoS ONE* 6: e18239. https://doi.org/10.1371/journal.pone.0018239
- Lehmann L., Aoki K., Feldman M. W. 2011. On the number of independent cultural traits carried by individuals and populations. *Phil. Trans. R. Soc. B* 366: 424 to 435. https://doi.org/10.1098/rstb.2010.0313
- Smolla M., Akçay E. 2023. Pathways to cultural adaptation: the coevolution of cumulative culture and social networks. *Evolutionary Human Sciences*. https://www.cambridge.org/core/journals/evolutionary-human-sciences/article/pathways-to-cultural-adaptation-the-coevolution-of-cumulative-culture-and-social-networks/F9294BDFD9169EF3CFA92B1314FEDD55
- Derex M., Bonnefon J.-F., Boyd R., Mesoudi A. 2019. Causal understanding is not necessary for the improvement of culturally evolving technology. *Nature Human Behaviour* 3: 446 to 452. https://doi.org/10.1038/s41562-019-0567-9
- Luchins A. S. 1942. Mechanization in problem solving: the effect of Einstellung. *Psychological Monographs* 54(6). https://doi.org/10.1037/h0093502
- Bilalić M., McLeod P., Gobet F. 2008. Why good thoughts block better ones. *Cognition* 108: 652 to 661. https://doi.org/10.1016/j.cognition.2008.05.005
- Kamin L. J. 1969. Predictability, surprise, attention, and conditioning. In Campbell and Church (eds), *Punishment and Aversive Behavior*. [M]
- Dohare S. et al. 2024. Loss of plasticity in deep continual learning. *Nature* 632: 768 to 774. [M] https://doi.org/10.1038/s41586-024-07711-7
- Simon H. A. 1971. Designing organizations for an information-rich world. [M]
- Sims C. A. 2003. Implications of rational inattention. *Journal of Monetary Economics* 50: 665 to 690. [M] https://doi.org/10.1016/S0304-3932(03)00029-1

**Demography, contact and loss**

- Henrich J. 2004. Demography and cultural evolution. *American Antiquity* 69: 197 to 214. [M] https://doi.org/10.2307/4128416
- Powell A., Shennan S., Thomas M. G. 2009. Late Pleistocene demography and the appearance of modern human behavior. *Science* 324: 1298 to 1301. [M] https://doi.org/10.1126/science.1170165
- Kline M. A., Boyd R. 2010. Population size predicts technological complexity in Oceania. *Proc. R. Soc. B* 277: 2559 to 2564. [M] https://doi.org/10.1098/rspb.2010.0452
- Premo L. S., Kuhn S. L. 2010. Modeling effects of local extinctions on culture change and diversity in the Paleolithic. *PLoS ONE* 5: e15582. [M] https://doi.org/10.1371/journal.pone.0015582
- Vaesen K., Collard M., Cosgrove R., Roebroeks W. 2016. Population size does not explain past changes in cultural complexity. *PNAS* 113: E2241 to E2247. https://pmc.ncbi.nlm.nih.gov/articles/PMC4843435
- Collard M., Ruttle A., Buchanan B., O'Brien M. J. 2013. Population size and cultural evolution in nonindustrial food-producing societies. *PLoS ONE* 8: e72628. [M] https://doi.org/10.1371/journal.pone.0072628
- Minc L. D. 1986. Scarcity and survival: the role of oral tradition in mediating subsistence crises. *Journal of Anthropological Archaeology* 5: 39 to 113. https://doi.org/10.1016/0278-4165(86)90010-3 (open copy: https://deepblue.lib.umich.edu/bitstream/2027.42/26239/1/0000319.pdf)

**Sampling and the record**

- Signor P. W., Lipps J. H. 1982. Sampling bias, gradual extinction patterns and catastrophes in the fossil record. *GSA Special Paper* 190: 291 to 296. [M] https://doi.org/10.1130/SPE190-p291
- Flessa K. W., Jablonski D. 1983. Extinction is here to stay. *Paleobiology* 9: 315 to 321. [M]
- Marshall C. R. 1990. Confidence intervals on stratigraphic ranges. *Paleobiology* 16: 1 to 10. [M] https://doi.org/10.1017/S0094837300009672
- Strauss D., Sadler P. M. 1989. Classical confidence intervals and Bayesian probability estimates for ends of local taxon ranges. *Mathematical Geology* 21: 411 to 427. [M]
- Sadler P. M. 1981. Sediment accumulation rates and the completeness of stratigraphic sections. *Journal of Geology* 89: 569 to 584. https://doi.org/10.1086/628623
- Surovell T. A., Brantingham P. J. 2007. A note on the use of temporal frequency distributions in studies of prehistoric demography. *Journal of Archaeological Science* 34: 1868 to 1877. https://doi.org/10.1016/j.jas.2007.01.003
- Surovell T. A. et al. 2009. Correcting temporal frequency distributions for taphonomic bias. *Journal of Archaeological Science* 36: 1715 to 1724. https://doi.org/10.1016/j.jas.2009.03.029
- Perreault C. 2019. *The Quality of the Archaeological Record*. University of Chicago Press. https://lib.asu.edu/shelf-life/quality-archaeological-record
- Key A. J. M., Roberts D. L., Jarić I. 2021. Statistical inference of earlier origins for the first flaked stone technologies. *Journal of Human Evolution* 154: 102976. https://kar.kent.ac.uk/87304
- Brown K. S. et al. 2012. An early and enduring advanced technology originating 71,000 years ago in South Africa. *Nature* 491: 590 to 593. https://doi.org/10.1038/nature11660
- Scerri E. M. L., Will M. 2023. The revolution that still isn't: the origins of behavioral complexity in *Homo sapiens*. *Journal of Human Evolution* 179: 103358. https://doi.org/10.1016/j.jhevol.2023.103358
- d'Errico F., Stringer C. B. 2011. Evolution, revolution or saltation scenario for the emergence of modern cultures? *Phil. Trans. R. Soc. B* 366: 1060 to 1069. https://pmc.ncbi.nlm.nih.gov/articles/PMC3049097

**Coast, shellfish and tides**

- Marean C. W. et al. 2007. Early human use of marine resources and pigment in South Africa during the Middle Pleistocene. *Nature* 449: 905 to 908. https://doi.org/10.1038/nature06204
- Marean C. W. 2014. The origins and significance of coastal resource use in Africa and Western Eurasia. *Journal of Human Evolution* 77: 17 to 40. https://keep.lib.asu.edu/system/files/c160/Marean_in_press_JHE-Origin_of_coastal_adaptations_for_circ.pdf
- Jerardino A., Marean C. W. 2010. Shellfish gathering, marine paleoecology and modern human behavior: perspectives from cave PP13B. *Journal of Human Evolution* 59: 412 to 424. https://digitalcommons.usf.edu/kip_articles/7239
- Fisher E. C., Bar-Matthews M., Jerardino A., Marean C. W. 2010. Middle and Late Pleistocene paleoscape modeling along the southern coast of South Africa. *Quaternary Science Reviews* 29: 1382 to 1398. https://doi.org/10.1016/j.quascirev.2010.01.015
- De Vynck J. C. et al. 2016. Return rates from intertidal foraging from Blombos Cave to Pinnacle Point. *Journal of Human Evolution* 92: 101 to 115. https://www.pubmed.gov/26989020/
- Loftus E. et al. 2019. Seasonal scheduling of shellfish collection in the Middle and Later Stone Ages of southern Africa. https://nora.nerc.ac.uk/id/eprint/522049/
- Bliege Bird R., Bird D. W. 2002. Constraints of knowing or constraints of growing? *Human Nature* 13: 239 to 267. https://link.springer.com/doi/10.1007/s12110-002-1009-2
- Hallmann N. et al. 2009. High-resolution sclerochronological analysis of the bivalve mollusk *Saxidomus gigantea* from Alaska and British Columbia. https://www.usgs.gov/publications/high-resolution-sclerochronological-analysis-bivalve-mollusk-saxidomus-gigantea-alaska
- Norris R. P. 2016. Dawes Review 5: Australian Aboriginal astronomy and navigation. https://arxiv.org/abs/1607.02215
- Hamacher D. W., Norris R. P. 2011. "Bridging the gap" through Australian cultural astronomy (message stick and moon phase, citing Mathews 1897). https://arxiv.org/abs/1103.1928
- Helfrich-Förster C. et al. 2021. Women temporarily synchronize their menstrual cycles with the luminance and gravimetric cycles of the Moon. *Science Advances* 7: eabe1358. https://pmc.ncbi.nlm.nih.gov/articles/PMC7840133
- Clue app analysis of 7.5 million cycles (company report, not peer reviewed). https://helloclue.com/articles/cycle-a-z/myth-moon-phases-menstruation
- Strassmann B. I. 1997. The biology of menstruation in *Homo sapiens*: total lifetime menses, fecundity, and nonsynchrony in a natural-fertility population. *Current Anthropology* 38: 123 to 129. [M] https://doi.org/10.1086/204592
- d'Errico F. 1989. Palaeolithic lunar calendars: a case of wishful thinking? *Current Anthropology* 30: 117 to 118. [M] Reply exchange: https://www.journals.uchicago.edu/doi/10.1086/203773
- Pagel M., Atkinson Q. D., Meade A. 2007. Frequency of word-use predicts rates of lexical evolution throughout Indo-European history. *Nature* 449: 717 to 720. [M] https://doi.org/10.1038/nature06176
- Rivers W. H. R. 1912. The disappearance of useful arts. [M]
