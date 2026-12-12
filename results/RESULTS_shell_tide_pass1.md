# Shell-tide pass 1: low-shore share against coast distance (review section 8.1, step 1)

Date: 2026-12-12. Branch: exp-shell1. Script: `scripts/shell_tide_pass1.py`. Counts: `results/shell_tide/counts.json`. Output table: `results/shell_tide/tables.md`. Data notes: `results/shell_tide/data_extraction.md`. Tide-band literature: `results/shell_tide/sclerochronology_notes.md`.

## Question

If people walked in from a distant camp on spring-tide days, layers laid down when the coast was far should hold more species that live only at the lowest shore levels. Those species can be reached only at spring lows.

## Order of work

1. The shore level of each species and the scoring rule were fixed from marine ecology sources and committed before any count was read (`results/shell_tide/shore_levels_frozen.md`, commit f1cad88).
2. Then counts and coast distances were collected from published tables.
3. Then each layer was scored with the frozen rule. Nothing in the rule was changed after the counts were seen.

The rule's weak point: most shore levels rest on snippets, secondary pages or memory. Only *Turbo sarmaticus* rests on a full text (McLachlan and Lombard 1981). The core sources (Branch 1971; *Two Oceans*; Stephenson and Stephenson 1972) could not be opened.

## What could be collected

| Site | Layers with tabulated MNI | Coast distance at that date | Read level |
|---|---|---|---|
| PP13B | LC-MSA Lower, Middle, Upper (Marean et al. 2007, Table 2) | Lower: "within 5 km" (Marean et al. 2010) or 5-10 km (Marean et al. 2007). Middle: 5-10 km. Upper: missing | MNI: table read. Distance: text only, no per-layer number |
| PP13B, MIS 5 layers | none | none | Jerardino and Marean 2010 (the full table) not obtained |
| PP5-6 | none. No published MNI table found | By stage only: MIS 5 about 1.4 km, MIS 4 about 15 km, MIS 3 about 8 km (Wilkins et al. 2017, citing Karkanas et al. 2015) | Distance: text and stage-level table read. Per-layer values missing |
| Blombos | none. Henshilwood et al. 2001 has no MNI table (full text read). Langejans et al. 2012 not obtained | "close to its present position" (text) | Missing |
| Klasies main | SMONE, BOS, SBLS (Wurz, Pickering and Mentzer 2022, Table 3) | missing | MNI: table read |

The Fisher et al. 2010 paleoscape paper and Compton 2011 could not be opened. No layer has a modelled coast distance read from a table.

## Scores (frozen rule)

Strict set: *Turbo sarmaticus*, *Scutellastra cochlear*, *S. argenvillei*, *Haliotis midae*, *Dinoplax gigas*, *Parechinus angulosus*, *Nucella squamosa*. Intervals are Jeffreys 95%. They treat each MNI as an independent pick, which is too generous, because shells are gathered in batches.

| Site | Layer | Age (ka) | Coast distance | Low-only / total MNI | Share | 95% interval | Broad set | Broad + *Choromytilus* |
|---|---|---|---|---|---|---|---|---|
| PP13B | LC-MSA Lower | 164 ± 12 | within 5 km or 5-10 km (text) | 1 / 25 | 4.0% | 0.4 to 17.3% | 4.0% | 8.0% |
| PP13B | LC-MSA Middle | 132 ± 12 | 5-10 km (text) | 5 / 60 | 8.3% | 3.2 to 17.3% | 8.3% | 10.0% |
| PP13B | LC-MSA Upper | 120 ± 7 | missing (high sea stand, so probably near) | 0 / 23 | 0.0% | 0.0 to 10.2% | 0.0% | 0.0% |
| Klasies | SMONE | about 106-110 or younger | missing | 100 / 198 | 50.5% | 43.6 to 57.4% | 50.5% | 50.5% |
| Klasies | BOS | over 110 | missing | 61 / 229 | 26.6% | 21.3 to 32.6% | 26.6% | 26.6% |
| Klasies | SBLS | over 110 | missing | 8 / 50 | 16.0% | 7.8 to 27.9% | 16.0% | 16.0% |

One coding question surfaced only on reading the counts. Wurz et al. list "*Diloma sinensis* (top shell)". The frozen table has *Oxystele sinensis* (broad set) and *Diloma* (not low). Under the rule as written, a name not in the table is not low-only, so it was scored that way. If *Diloma sinensis* is the same animal as *Oxystele sinensis* under a newer name, the broad-set share for BOS would rise from 26.6% to 45.9%. The strict result does not change.

## Test of the prediction

**It cannot be run.** The test needs layers with known, different coast distances. We have:

- two PP13B layers with a distance, both given in words as about 5-10 km, so no contrast;
- one PP13B layer presumed near the coast, with no number;
- three Klasies layers with no distance at all.

The one contrast available is weak. In PP13B, the two "far" layers pooled have 6 low-only of 85 (7.1%). The "presumed near" layer has 0 of 23. If the near layer had the far rate, 0 of 23 would happen about 18% of the time. So the direction matches the prediction, but chance explains it easily, and the "near" distance is assumed, not read.

The big difference in the table is between sites, not between distances. Klasies has 16 to 51% low-only shellfish, mostly *Turbo*; PP13B has 0 to 8%, mostly *Perna*. That difference says more about local shore type, what each team counted, and the date than about tides. It cannot be read as a tide effect.

## The transport confound, plainly

Far from the shore, people carry home only the best items. Large *Turbo* and abalone are among the best, and they also live at the lowest shore levels. So a rising low-shore share with distance is what transport alone would predict, with no tide planning at all. This pass could only ever suggest. With the data at hand it cannot even suggest.

A second confound runs the other way. The lowest-shore species are reachable only at spring lows anyway. So their share says when people collected, not whether they planned it. The review's step 2 (a mid-shore species, read for tide phase at death) is the only clean test.

## Can tide phase at death be read from shells? (step 2 groundwork)

From `results/shell_tide/sclerochronology_notes.md`, with read levels:

- **Saxidomus gigantea** (modern, British Columbia): Hallmann, Burchell, Schöne et al. 2009 (*J. Archaeol. Sci.* 36:2353) say collection date can be found "to the nearest fortnightly cycle". Abstract and first page only. How this was checked is unknown.
- **Archaeological Saxidomus** (Burchell et al. 2013; Leclerc et al. 2024; Bassett, Andrus and West 2018): seasonal resolution only. Abstracts.
- **The only known-date test found failed.** Cerreto 1992 tested three "fortnightly ridge" methods on *Chione* clams of known death season. None beat 36.8% correct. Full text read. It used outer ridges, not inner bands, but it is a clear warning.
- **Phorcus lineatus**: tidal-scale increments identified (García-Escárzaga et al. 2019). A fortnightly reading was not confirmed in what was seen.
- **Patella vulgata**: tidal band formation is "disturbed" (Cudennec and Paulet 2022, abstract). This counts against limpets as tide clocks.
- **Cerastoderma**: the spring-neap effect on growth is only about 5-10% (snippet).
- **Perna perna**: no one has read growth or tidal bands for this purpose, in modern or ancient shells. Modern growth and calcein-marking work exists (Kaehler and McQuaid 1999; McQuaid and Lindsay 2000; snippets).
- **Cape limpets**: tidal micro-bands are reported in modern *Scutellastra granularis* (Rhodes PhD, snippet), but shell erosion made them unreadable. Nothing on *Cymbula* or ancient *Scutellastra*.
- **Turbo sarmaticus**: seasonal oxygen isotopes on opercula only, cool versus warm season (Loftus et al. 2019, full text). No tidal reading.

**Who could run a blind trial on modern shells of known collection date** (public affiliations; verification level in the notes): Bernd Schöne (Mainz); Meghan Burchell (Memorial University); Fred Andrus (Alabama); Donna Surge (UNC Chapel Hill); Amy Prendergast (Melbourne); Igor Gutiérrez-Zugasti or Asier García-Escárzaga (Cantabria, from memory); Christopher McQuaid (Rhodes), for a known-date *Perna* collection; Judith Sealy (UCT) and Emma Loftus, for local archaeological material.

The order the review proposes still holds: a blind trial on modern *Perna* first. Nothing published shows it would work. The *Patella* and *Cerastoderma* results suggest the fortnightly signal may be too weak in many taxa.

## Verdict

- **Pass 1 is not testable on published, readable tables.** Two of four sites gave no MNI table, and no layer gave a modelled coast distance as a number.
- **What we have neither supports nor counts against tide timing.**
- **The tide-phase method (step 2) is unproven for any Cape species.** It has one unvalidated claim in a Canadian clam and one failed known-date test.

## How much rests on summaries

- Counts: both MNI tables read directly (Marean et al. 2007; Wurz et al. 2022). No count was taken from a summary.
- Coast distances: all from text statements, none from a table of modelled values.
- Shore levels: 1 of 33 species from a full text, about 3 from partial text, the rest from abstracts, snippets, secondary pages or memory.
- Tide-band literature: mostly abstracts and snippets. Two full texts (Cerreto 1992; Loftus et al. 2019).

## What would make pass 1 runnable

1. Jerardino and Marean 2010 (PP13B, all aggregates, with coast distances).
2. Fisher et al. 2010 QSR and Karkanas et al. 2015 (per-layer modelled distances for PP13B and PP5-6).
3. Langejans et al. 2012 and 2017 (Blombos and Klasies MNI by phase).
4. Any PP5-6 shellfish MNI table, if one has been published.
5. A check of the memory-based shore levels against *Two Oceans*, before scoring, without changing the frozen strict set.
