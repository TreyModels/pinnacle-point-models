# Shell-tide test, pass 1 (published tables only)

12 Dec 2026. Branch `shell-pass1`. Asked for in `docs/brainstorm/2026-12-12-mechanism-review.md` section 8.1, step 1.

## Short answer

**The test could not be run.** It needs dated layers that have both species counts (MNI) and a coast distance in kilometres. From open sources I could read one such count table (Klasies River, three layers) and one distance table (Pinnacle Point 13B, 149 to 179 ka). They do not overlap. No layer has both numbers. So there is no slope of low-shore share against coast distance to report, with or without intervals.

The main count tables (Jerardino and Marean 2010 for PP13B; Henshilwood et al. 2001 and Langejans et al. 2012 for Blombos and Klasies; Dusseldorp and Langejans 2013 for distance by layer) are behind paywalls or on repositories this network could not reach. I did not work around any of them.

What can be said from the one table I read:

- At Klasies River main site (Wurz et al. 2022), the strict low-shore share is 51% in SMONE (younger than 106 ka), 27% in BOS and 16% in SBLS (both older than 110 ka). The differences are larger than the intervals.
- Almost all of that share is one species, *Turbo sarmaticus*. Without *Turbo*, the share is 5%, 5% and 5% in all three layers.
- No coast distance in kilometres is published for these layers in anything I read. The authors say only that the shore was close at Klasies in many low-sea-level periods. So the Klasies change cannot be tied to distance. Wurz et al. read it as a change in shore type (more sheltered after the hiatus).

## Step 1: shore levels fixed before the counts

Committed first, in `results/shell_tide/shore_levels.csv` and `SHORE_LEVELS_fixed.md` (commit 2a3010e). Summary:

| Class | Taxa |
|---|---|
| LOW_ONLY (spring lows) | *Scutellastra cochlear*, *S. argenvillei*, *S. tabularis*, *S. barbara*, *Haliotis midae*, *Dinoplax gigas*, *Turbo sarmaticus* |
| LOW_MID (densest low, reachable most days) | *Perna perna*, *S. longicosta*, *Oxystele sinensis* |
| MID / MID_HIGH | *Cymbula oculus*, *S. granularis* |
| SANDY (left out) | *Donax serra* |
| UNASSIGNED (kept in denominator) | *Burnupena*, *Helcion*, *S. miniata*, *Choromytilus*, *Aulacomya*, indeterminate limpets and mussels, "other" |

Shares are MNI of the class over MNI of all rocky-shore taxa. Strict = LOW_ONLY. Broad = LOW_ONLY + LOW_MID.

Weak points of the shore table:

- The primary zonation source, Branch (1971, *Zoologica Africana*), did not load. Most placements rest on secondary pages (Wikipedia citing Branch et al., *Two Oceans*; SeaLifeBase; SANBI) or search summaries. The `how_read` column says which.
- *Turbo sarmaticus* decides the answer. It is placed LOW_ONLY because adults live in the lower littoral and shallow subtidal to about 8 m and are "nearly always submerged" (Loftus et al. 2019, citing Branch et al. 2007). But its young live higher on the shore. Its operculum also survives better than most shells.
- *Perna perna* is placed LOW_MID. Archaeologists often call it a mid-intertidal species (Voigt 1982, as cited by Wurz et al. 2022). Mussel ecologists put it in the lower mussel zone (Branch et al. 2023; McQuaid lab abstracts). Both are true in part. Its upper edge can be picked on ordinary low tides.
- One count table (Wurz et al. 2022) was opened while I was searching for ecology sources, before the shore table was written. I note this for honesty. The shore classes follow the ecology sources, not that table.

## Step 2: what was found, layer by layer

Numbers from `scripts/shell_tide_effort_pass1.py`; data in `results/shell_tide/layer_counts.csv` and `coast_distance.csv`.

| Site, layer | Age | Rocky MNI | Strict share (95% CI) | Broad share (95% CI) | Strict without *Turbo* | Coast distance |
|---|---|---|---|---|---|---|
| KRM SMONE | under 106 ka | 197 | 50.8% (43.8 to 57.7) | 93.4% (89.0 to 96.1) | 5.8% (2.7 to 12.1) | not published as a number |
| KRM BOS | over 110 ka | 227 | 26.9% (21.5 to 33.0) | 81.5% (75.9 to 86.0) | 4.6% (2.3 to 8.8) | not published as a number |
| KRM SBLS | over 110 ka | 49 | 16.3% (8.5 to 29.0) | 61.2% (47.2 to 73.6) | 4.7% (1.3 to 15.5) | not published as a number |
| PP13B LC-MSA | about 164 ka | missing | missing | missing | missing | 4.6 to 10 km near 164 to 168 ka (model) |
| PP13B later layers | 90 to 150 ka | missing | missing | missing | missing | missing beyond 149 ka |
| PP5-6 LBSR, ALBS | before 74 ka | missing | missing | missing | missing | "relatively close" |
| PP5-6 SADBS on | 74 to 71 ka on | missing | missing | missing | missing | over 10 km |
| Blombos M1 to M3 | about 100 to 72 ka | missing | missing | missing | missing | missing |

What the PP13B summaries say, without counts: *P. perna* dominates the LC-MSA by MNI and mass, then *Turbo*, then limpets (*S. argenvillei* and Patellidae) (Marean et al. 2007 SI, text). Brown mussels are "overwhelmingly dominant" in LC-MSA Upper. That is the order one would expect if people collected on ordinary low tides, but without counts it is not evidence either way.

## The transport confound, plainly

Even with all the data, this pass can only suggest. When the shore is far, people carry home fewer, better items, and often shuck them on the beach. Low-shore species such as *Turbo* and abalone are large and rich, so they would rise in a far-shore layer even if visits ignored the tide. Their opercula and thick shells also survive transport and burial better than mussel shell. So a rise in low-shore share with distance could be (1) visits timed to spring tides, (2) choosier carrying, or (3) better survival of the low-shore parts. Pass 1 cannot separate these. Only the growth-band test (step 2 of section 8.1) can, because it dates the death of each shell to a tide phase whatever the species mix.

The Klasies result shows the problem. The strict share swings from 16% to 51%, but all of the swing is *Turbo*. Strip *Turbo* out and the low-shore share is flat at about 5%.

## Who reads tide phase in shells

| Work | Taxon | What was shown | How I know |
|---|---|---|---|
| Hallmann et al. 2009 (co-authors Burchell and Schöne, Mainz [M]) | *Saxidomus gigantea* (butter clam) | Season of collection to about the nearest fortnightly cycle | search summary only |
| García-Escárzaga, Gutiérrez-Zugasti, Schöne et al. 2019, *Chem. Geol.* 526 (Cantabria, Mainz) | *Phorcus lineatus* (topshell) | Growth lines and increments are set by semidiurnal tides; aims to tell spring from neap tide at harvest | abstract read; tide-at-harvest claim from search summary |
| Ekaratne and Crisp 1982, 1984 (Menai Bridge, Bangor [M]) | intertidal gastropods (and chitons, Jones and Crisp 1985) | Tidal micro-growth bands, and dating methods based on them | search summary only |
| Richardson and colleagues (Bangor [M]) | *Mytilus edulis*, *Cerastoderma edule* | Tidal microgrowth in a mussel and a cockle; mussel growth lines are hard to see because of shell geometry | search summary only |
| Loftus et al. 2019 (Oxford, now Cambridge; with Lee-Thorp, Leng, Marean, Sealy) | *Turbo sarmaticus* opercula from KRM, PP5-6 and LSA sites | Season of death from oxygen isotopes. Opercula show visible growth increments. Tide phase not attempted | full text read |

**Not found:** any study of tidal or fortnightly growth bands in *Perna perna*, in the Cape limpets, or in *Turbo sarmaticus* opercula. The mussel work above suggests *Perna* will be hard. A limpet or *Turbo* operculum is the more likely candidate.

**Who could run the blind trial.** It needs modern shells of known collection date and tide, and a lab that can count tidal increments.

- **Best single contact: Bernd Schöne's sclerochronology group, University of Mainz.** It is on both the *Saxidomus* and the *Phorcus* tide work and has the micro-growth methods.
- For a gastropod protocol close to the Cape species: Igor Gutiérrez-Zugasti and Asier García-Escárzaga (Universidad de Cantabria), who ran the *Phorcus* work with Schöne.
- For modern Cape shells of known date: the African Centre for Coastal Palaeoscience at Nelson Mandela University (Marean, De Vynck), which has run dated foraging trials on this coast, and Emma Loftus (Cambridge), who already samples *Turbo* opercula from these sites.

A sensible trial: 30 to 60 modern *Turbo* opercula and limpets collected on logged dates across two lunar months, read blind by the Mainz group. Pass if spring versus neap is called right well above 50%.

[M] = affiliation from memory, not checked.

## Sources and how each was read

| Source | What was used | Read |
|---|---|---|
| Wurz, Pickering, Mentzer 2022, *Front. Earth Sci.* 10:1001370 | KRM Table 3, MNI by species for SMONE, BOS, SBLS; coast text | **table read** (open PDF) |
| Marean et al. 2007, *Nature* 449, Supplementary Information | PP13B distance by age, 149 to 179 ka (SI Table 1); shellfish text | **table read** (SI); shellfish text only |
| Loftus et al. 2019 post-review MS (NORA 522049) | PP5-6 and KRM coast distance text; *Turbo* habitat | full text read |
| Branch et al. 2023, *Front. Mar. Sci.* 10:1190456 | *S. granularis* zonation (Table 1); *Perna* lower on shore | full text read |
| Baliwe et al. 2022, *Front. Mar. Sci.* 9:893260 | zone heights; limpets common low | full text read |
| Wikipedia species pages (citing Branch et al. *Two Oceans*, Kilburn and Rippey) | zonation for several limpets, *Dinoplax*, *Oxystele* | secondary |
| SeaLifeBase (*Turbo*, *Haliotis*); SANBI (*C. oculus*); Tarr 1993 | depth ranges | summary pages / search summary |
| Rius and McQuaid 2006; Bownes and McQuaid 2006 | *Perna* low, *Mytilus* high | abstracts via search |
| Jerardino and Marean 2010 *JHE*; Henshilwood et al. 2001 *JAS*; Langejans et al. 2012 *QI*; Dusseldorp and Langejans 2013 *SAH*; Fisher et al. 2010 *QSR*; Thackeray 1988 | the counts and distances the test needs | **not read** (closed or unreachable) |
| Branch 1971 *Zool. Afr.* 6 | primary zonation | **not read** (repository timed out) |

## What would make pass 1 runnable

1. The PP13B MNI table by stratigraphic aggregate (Jerardino and Marean 2010, Table 2 or similar) and the matching distances from Fisher et al. 2010. Trey or a colleague with library access can supply these.
2. The Blombos and Klasies tables in Langejans et al. 2012, and the distance-by-layer estimates in Dusseldorp and Langejans 2013. That paper is the closest prior work: it already asks how marine foods change with transport distance at Blombos and Klasies.
3. PP5-6 species counts. I found none in open sources.

With those, about 15 to 25 dated layers would exist. That is enough for a logistic regression of strict share on distance with site effects, and the *Turbo* sensitivity run.
