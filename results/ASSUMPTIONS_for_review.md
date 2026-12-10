# Pinnacle Point to behavioral modernity: all assumptions, for review

Prepared 9 Dec 2026 for an outside reviewer (Astra). Code and results are in `Downloads/tide_abm/` on Trey's Mac (also `~/domus-tide`). Each assumption below is marked:

- **[E]** supported by published evidence (source named)
- **[H]** a hypothesis we are testing
- **[A]** a modelling assumption or invented number with no source

Model years are not calibrated to real dates anywhere.

---

## 1. The story (hypothesis chain)

| # | Assumption | Status |
|---|---|---|
| S1 | Behavioral modernity is a stack of notches, each changing what people can refer to and act on, not a single brain upgrade. | [H] Trey's "Hominids" panel; "Behavioral Neoteny" paper |
| S2 | Around 164 ka at Pinnacle Point, coastal shellfish were reachable only at daylight spring low tides, so using them well needs a moon-plus-hour calendar. | [E] for shellfish use and tidal constraint (Marean et al.); the daylight-spring-low physics is computed in `tide.py` |
| S3 | That calendar is hard to discover: no single cue (season, moon, hour) pays on its own. | Model result from real tide physics (`tide.py`, frame values) |
| S4 | Calendar knowledge is stored in ritual, myth and marks (a mnemonic, not science). | [H]; analogues [E]: the Yolŋu moon-tide story (Hamacher; Warner 1937), Pacific wayfinding star compass (Mau Piailug), Lynne Kelly's memory spaces |
| S5 | Calendar keepers become the first priests; priest and chief roles start together; prediction becomes authority. | [H] |
| S6 | Keepers may restrict knowledge through secrecy and initiation (opportunity hoarding, Tilly). | [H]; two versions to compare, secret and open |
| S7 | Surplus from the windfall pays for a "cooperative nest" that keeps young people learning into early adulthood (social overshoot, the invented teenager). | [H] Trey, "Behavioral Neoteny" |
| S8 | Competence-gated rites of passage graduate youths into roles; visible markers (beads, tattoos) certify who can do what. | [H]; ethnographic rites [E]; beads from about 142 ka [E] |
| S9 | Knowledge is spread across people (Hidalgo's personbyte); no one person holds the whole bow. | [E] concept (Hidalgo 2015); [H] for the Middle Stone Age |
| S10 | Bigger, better-connected groups keep more culture (Henrich's collective brain). | [E] (Henrich 2004; Muthukrishna & Henrich) |
| S11 | The bow is a many-part technology: stored-energy concept, string, straight shafts, fletching, hafted points with compound glue, possibly poison. | [E] for the components; Sibudu adhesives |
| S12 | The bow roughly doubled to tripled hit rates, opened medium, small and fast prey and birds, was weak on very large game, and allowed family-scale hunting. | [E] Bettinger 2013; Tomka 2013; Churchill 1993 |
| S13 | The bow enables cheap lethal force at a distance, so coercion and warfare become cheap (enforcement layer). | [H] (Bingham & Souza 2013; Blitz & Porth); contested |
| S14 | Calendar keepers backed by enforcement lead to exclusion from shellfish beds, tribute, and moka-style long debt cycles. | [H] |
| S15 | Southern Cape culture "percolated" in a refuge and spread east during a humid window soon after about 70 ka, before the out-of-Africa expansion. | [E] proposal (Rito et al. 2019); the Khoe-San deep split means mainly culture moved, not the southern population |
| S16 | There were several exits from Africa, most failing (Mandrin-type: a bow-using group stayed about 40 years). | [E] for Mandrin (Metz et al. 2023); [H] for the general pattern |
| S17 | Shocks (Younger Dryas-type cold, drought, shore failure) select which institutions survive; hardship may force pooling and enforcement. | [H] |
| S18 | Dispersers caused megafauna loss and burned landscapes, changing vegetation, albedo and carbon, and amplified or advanced deglaciation. | [H]; magnitudes [E]: about 0.2 °C regional (Doughty et al. 2010), about 0.175 °C global maximum (Climate of the Past 2013). Deglaciation is orbitally paced in the standard account. |
| S19 | Beringian migrants carried a portable core package plus a cold kit; from it came independent inventions in the Americas. | Independent inventions [E]; "single core package" [H] |
| S20 | Lost skills mostly fade from disuse after moving to ecosystems where they do not apply, not from crowding. | [H] Trey; implemented from rev B4 |

---

## 2. Model family

| File | Purpose |
|---|---|
| `tide.py` / `mc.py` | Tide physics plus individual learners; ritual as a memory aid; paired with/without ritual |
| `econ.py` / `mc_econ.py` | Three economies (reactive foraging, scheduled hunting, shellfish); stepping-stone test |
| `tree.py`, `tree2.py` / `mc_tree.py`, `mc_alloc.py`, `mc_b2.py` | Tech tree near the windfall; teaching allocation; Henrich vs Hidalgo; nutrition |
| `tree3.py`, `tree4.py` / `mc_b3.py`, `mc_b4.py` | Frontier and bow; then no skill cap, with fading by disuse |
| `tree5.py` / `mc_b5.py` | The package: learning window, graduation gate and markers, child death, reconstruction |

Older: rev7 to rev10a (JS, `domus-rev*`), described in earlier bridge posts.

---

## 3. Environment (tide physics, `tide.py`)

| Assumption | Value | Status |
|---|---|---|
| Tide from 8 harmonic constituents with standard astronomical arguments | M2 0.72, S2 0.38, N2 0.16, K2 0.10, K1 0.06, O1 0.04, P1 0.02, Sa 0.04 m | Speeds and arguments [E]; amplitudes are approximate south Cape values [A] |
| Spring-tide lag after new/full moon | about 1.5 days (S2 phase lag 37° from M2) | [A], typical value |
| Clock hour of spring low tide | 9 h default; swept 6 to 12 h | [A]; real Pinnacle Point value not checked |
| Exposure level needed to reach shellfish | −0.75 m; swept −0.95 to −0.5 m | [A] |
| Latitude for daylight | 34.2° S | [E] |
| Calm-sea probability by two-month season | 0.70, 0.60, 0.40, 0.35, 0.50, 0.65 (winter swell) | [A] |
| Cue resolution | Moon: none / quarter / 30 day-bins; season: 6 bins; time: 6 two-hour slots, 6:00 to 18:00 | [A] |
| Inland fallback return | 0.25 of a shellfish success; swept 0.15 to 0.35 | [A] |

---

## 4. Individual learning (`tide.py`, `econ.py`)

| Assumption | Default (range swept) | Status |
|---|---|---|
| 6 seasons × 4 foraging days per year | fixed | [A] |
| Choice by Thompson sampling from own success counts, read through a "frame" (which cues are attended) | — | [A] learning rule |
| Memory retained per year | 0.8 (0.5 to 0.95) | [A] |
| Rate of trying a neighbouring frame | 0.01 per year (0.001 to 0.03) | [A] |
| Trial length before keep/revert | 4 years (2 to 8) | [A] |
| Copying fidelity of a frame | 0.9 (0.6 to 1.0) | [A] |
| Depth of experience passed on | 0.5 (0 to 1) | [A] |
| Payoff bias in teacher choice | 5 (0 to 20) | [A] |
| Vertical (parent) teaching share | 0.5 (0 to 1) | [A] |
| Adult migration between neighbouring bands | 0.02 per year (0.001 to 0.1) | [A] |
| Annual adult mortality | 0.03 | [A] |
| Bands and size | 20 bands × 25 (10 to 40), ring; coastal share 0.4 (0.2 to 0.6) | [A] |
| Ritual (rev T2b): a copied trait that slows forgetting and raises teaching fidelity and depth | strength 0.5 (0 to 1); time cost 0.1 (0 to 0.3); mutation 0.001 (0.0001 to 0.01) | [H] mechanism; numbers [A] |
| Scheduled hunting (`econ.py`): herd in one season, mostly at dawn and dusk (paired control: any hour) | success 0.8 (0.6 to 1.0); off-season 0.05 | [A] |

---

## 5. Tech tree and community (`tree2.py` to `tree5.py`)

| Assumption | Default (range) | Status |
|---|---|---|
| Notch L needs 2 + L/2 part-skills; tree depth | 10 notches (16 from B4) | [A] |
| A notch works if every part (and every lower notch) has a proficient holder in the band | — | [A], operationalises Hidalgo |
| Each working notch multiplies food | 1.08 (1.03 to 1.15) | [A] |
| Proficiency threshold to count as performable | 0.5 | [A] |
| Copying loss and noise | 0.1 (0 to 0.3), sd 0.1 (0.02 to 0.2) | [A] |
| Copy the best holder vs a random holder | 0.5 (0 to 1) | [A] |
| Practice toward a ceiling = copied level + headroom | headroom 0.15 (0.05 to 0.3); rate 0.05 (0.01 to 0.1) | [A] |
| Linking cost: each extra person needed to cover a notch's parts must cooperate | reliability 0.9 (0.5 to 1.0) per link | [A] |
| Personbyte cap (B2 and B3 only; removed from B4) | 3 skills (2 to 6) | [A]; judged a defect |
| Learning cost (B4 on) | 3 years per skill (1 to 6); encoding cuts this by 0.3 (0 to 0.8); extra cost per skill held 0.03 (0 to 0.1); adult learning rate 0.2 of youth | [A] |
| Habitat-specific skills fade where they do not apply | 30% of parts local (10% to 50%); fade 0.15 per year × (1 − encoding) | [H] Trey; numbers [A] |
| Teaching allocation: youths assigned to the part the band holds fewest of, vs a random elder's skill | 0.5 mix (0 to 1) | [A]; operationalises window administration ("How to Build a Human Scientist") |
| Invention of a missing next-notch part by adults | 0.002 per person-year (0.0005 to 0.005), × (1 + 5 × spare food) | [A] |
| Reconstruction of a lost part by its best partial holder (B5b) | 0.2 per year (0.02 to 0.5) | [H] Trey; number [A] |
| Shellfish nutrition speeds learning and raises headroom (B2) | 0 (0 to 0.5) | [H] (coastal-diet literature, contested); number [A] |

---

## 6. Demography

| Assumption | Value | Status |
|---|---|---|
| Food per head = tech multiplier × habitat × crowding + windfall share | crowding linear to a ceiling of 2.4 × band size | [A] |
| Births 0.036 × food per adult aged 12 to 44; deaths 0.02 ÷ food (all ages) | stationary at food = 1 | [A] |
| Coastal windfall | 0.6 (0.2 to 1.0) of normal food, shared over the band | [A] |
| Extra child death before age 5 (B5b) | 0 (0 to 0.5), fertility scaled up to compensate | [A]; real foragers: roughly half survive to 15 (Gurven & Kaplan 2007) [E] |
| Band splits at twice normal size; pioneer parties of a third of the band bud when above normal size | budding 0.05 per year (0.01 to 0.2) | [A] |

---

## 7. Frontier and bow (`tree3.py` to `tree5.py`)

| Assumption | Default (range) | Status |
|---|---|---|
| World: 16 home habitats plus 24 empty frontier habitats in a line | — | [A] |
| Frontier food without bow | 0.75 of home (0.6 to 0.95) | [A]; judged unrealistic |
| Bow: 8 parts (5 to 10); needs notch 3 (1 to 5) | — | [A] |
| Bow narrows frontier gap | 0.6 (0 to 1) | [A] |
| Bow benefit at home | +3% food | [A]; **judged wrong** (see 9) |

---

## 8. The package (`tree5.py`)

| Assumption | Default (range) | Status |
|---|---|---|
| Band norm for adulthood age | starts 16 (16 to 28), range 14 to 30 | [H] |
| Youths in window produce a fraction of an adult share | 0.3 (0.1 to 0.6) | [A] |
| Learning intensity in window | 1.0 (0.4 to 1.0) | [A] |
| Norm changes by random drift (0.01 per year) and by copying better-fed neighbours (0.02) | — | [A]; **judged wrong** (see 9) |
| Graduation gate: adult only once proficient in a part, else up to 5 more years; graduates wear markers | — | [H] |
| Markers raise link reliability and teacher-finding | strength 0.5 (0 to 1) | [H] |

---

## 9. Known flaws

**Fixed:**

- personbyte as hard slots
- yearly cooperation roll counted as losing the bow
- bow invention diverting from the main stack
- no reconstruction from partial knowledge
- one Thompson draw per cell instead of per belief
- frame-trial discoverers counted mid-trial
- child survival too optimistic
- inland collapse under high child death (fertility now compensates)

**Open, judged wrong, not yet fixed:**

1. The bow gets a flat +3% at home. Should be a new prey class (medium, small, fast game and birds), with spear and spear-thrower better on very large game, plus family-scale hunting and smaller groups.
2. Learning time is treated as scarce. Should be the time left after subsistence ("original affluent society", Sahlins); tight only in lean times.
3. The window norm drifts randomly. Should respond to maternal-help pressure, surplus and the payoff of skills.
4. The neoteny test used the starting window, not the realised window.
5. Frontier is uniformly poorer, and colonisation is by small budding. Needs real habitats, climate windows, group-scale moves.
6. No prey classes, so no megafauna, overkill or bow-versus-spear-thrower logic.
7. Priests, secrecy, coercion, tribute and debt are not in the current (B-series) models. They were in rev9 (JS) with a broken hoarding rule: insiders were any lineage holding a keeper, so the knowledge spread to everyone.
8. No shocks.
9. Climate and geography are not data-driven. To-do on the bridge: Beyer et al. 2020, Krapp et al. 2021, Timmermann & Friedrich 2016; sea level from Spratt & Lisiecki 2016.

---

## 10. What the runs found so far (for context)

- **Tide physics:** single cues worthless; moon plus hour together pay about 0.45 to 0.53 against a 0.25 fallback.
- **Individual learners:** the tide map is found and lost often (median about 7 origins in 4,000 years) but rarely held by more than 1% of coastal adults. Ritual as a memory aid adds about +2 percentage points. Scheduled hunting never took hold either.
- **Communities:** the windfall raises the community stack by about 1.5 to 2 notches, through more people, not more skill per person. Assigning youths to gaps roughly doubles skills held. Copying quality and band size matter most; linking cost mattered only for the 8-part bow.
- **Package (B5b):** removing the windfall costs about 2.1 coastal notches; removing the long window about 1.0; removing graduation about 1.0 (inland 1.1); markers' strength itself had no effect. Bands converged on adulthood at about 20 to 21 without being pushed. Child death up to half of births changed nothing harmful. The bow lowered the stack, which is traced to the +3% assumption.
- **Spread into empty land:** failed in every version.

---

## 11. Questions for the reviewer

1. Which [A] numbers most need a source, and which published values exist (tidal constants for Mossel Bay; forager time budgets; apprenticeship lengths; bow hit rates by prey size)?
2. Is "a notch works only if every part has a proficient holder" the right operationalisation of distributed knowledge, or should partial capability give partial returns?
3. How should the window norm be determined: maternal-help pressure, surplus, payoff of skills? What evidence pins it down?
4. Is there a fair, non-circular way to model secrecy and initiation that does not leak (the rev9 failure)?
5. Are the evidence checks (intermittent use, repeated independent origins, losses) the right archaeological signatures, and what else could falsify the story?
6. Are any story-level claims above stated more strongly than their sources support?
