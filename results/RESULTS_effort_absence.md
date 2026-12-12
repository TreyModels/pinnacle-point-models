# Effort-conditioned absence: pass 1 (review section 8.3, item 1)

Date: 2026-12-12. Branch: exp-shell1. Script: `scripts/effort_absence_pass1.py`. Inputs: `results/effort_absence/cases.json`. Output tables: `results/effort_absence/tables.md`. Data notes with a read level for every number: `results/effort_absence/data_extraction.md`.

## Question

d'Errico et al. (2026, JRAI 32(S2):50-82, p. 21, full text read) accept that some gaps in the African MSA come from poor visibility, but say "other absences are robust". They give four:

1. No deliberate engravings in the well-dug North African MSA.
2. No fully shaped ostrich eggshell (OES) beads in North Africa until the Holocene.
3. Almost no bone tools at Horn of Africa MSA sites.
4. No shell beads at Panga ya Saidi (PYS) before about 60 ka, though later layers are rich in them.

For each, the test is: given the find rate where the trait is present, how likely is the count seen in the volume dug where it is (nearly) absent?

## Method

Finds are treated as Poisson in excavated volume. The rate is learned from the layers where the trait is present, with a Jeffreys prior. The chance of the observed count or fewer in the test volume is then a negative binomial. A preservation factor f scales the test volume (f = 0.5 means half the dug sediment could have kept a bead). Where only fragment counts exist (engraved versus total OES), the same logic uses a beta-binomial with total fragments as the effort measure.

A gap counts as "real" here if P is below 0.05 at f = 0.5.

## Data actually available

| Item | Effort measure | What we have | Read level |
|---|---|---|---|
| PYS shell beads | m3 per layer | Volumes for the 12 shell-bearing layers (Faulkner et al. 2021, Table 1). Missing for L7, L12-14, L17-19 | Table read |
| PYS bead counts | count per layer | Conus spire beads: 1 in L16, 1 in L10, 17 in L8-9. Zeros elsewhere are inferred from text | Submitted manuscript of d'Errico et al. 2020, text only. Published tables not read |
| PYS lithics per layer | count | Missing (in Shipton et al. 2021 Table 3, not in the version we could get). Total 44,920 read | Text only |
| Engraved OES, Diepkloof, Klipdrift, Apollo 11 | total OES fragments | Engraved and total per unit | Table read, but a secondary compilation (PLoS ONE 2026 e0338509). Primary tables (Texier 2013; Henshilwood 2014) not read |
| North African engravings and OES beads | volume or lithics | Missing. Likely source (Barton et al. 2025, JRAI) could not be opened | Not read |
| Horn bone tools | volume or lithics | Missing. Not searched beyond the d'Errico statement | Not read |

So only item 4 can be tested, and only in part. Items 1 to 3 remain untested.

## Results

### Panga ya Saidi shell beads (item 4)

| Test | Present rate | Test volume | Seen | Expected | P(<= seen), f=1 | f=0.5 | f=0.25 |
|---|---|---|---|---|---|---|---|
| L15+L16 (67-62 ka) vs L8-9 (33-25 ka) | 17 in 3.41 m3 | 1.29 m3 | 1 | 6.4 | 0.021 | 0.18 | 0.52 |
| L15 alone (62 ka) vs L8-9 | 17 in 3.41 m3 | 0.50 m3 | 0 | 2.5 | 0.091 | 0.29 | 0.53 |
| L15+L16 vs L8-11 (48-25 ka) | 18 in 7.77 m3 | 1.29 m3 | 1 | 3.0 | 0.21 | 0.55 | 0.82 |
| L10+L11 (48 ka) vs L8-9 | 17 in 3.41 m3 | 4.36 m3 | 1 | 21.7 | <0.001 | 0.001 | 0.041 |
| L15+L16 vs L10+L11 | 1 in 4.36 m3 | 1.29 m3 | 1 | 0.3 | 0.91 | 0.97 | 0.99 |

What this says:

- **The pre-60 ka layers with known volume were dug too thinly to call the absence robust.** L15 and L16 together are 1.29 m3. At the L8-9 rate they should hold about 6 beads, and they hold 1. That is unlikely only if every bit of sediment kept its beads (P = 0.02). With half lost to preservation it is not unlikely (P = 0.18).
- **And it is not an absence.** L16 has one Conus spire bead (Shipton et al. 2018 call it the earliest bead; d'Errico et al. 2020 add a caveat). The d'Errico 2026 claim sets this specimen aside.
- **The real jump is at about 33 ka, not at 60 ka.** L10 and L11 (about 48 ka) are well dug (4.36 m3) and hold one bead. At the L8-9 rate they should hold about 22. This gap survives even at f = 0.25. So the record shows beads rare from 67 to 48 ka, then common from 33 ka. The rise is real; the "before 60 ka" boundary is not where the evidence puts it.
- **The beadless older layers (L12-14, L17-19) cannot be tested**, because their volumes are missing. The table below gives the volume they would need for zero beads to be unlikely (P < 0.05).

| Rate assumed | Volume needed, f=1 | f=0.5 | f=0.25 |
|---|---|---|---|
| L8-9 rate | 0.64 m3 | 1.27 m3 | 2.55 m3 |
| L8-11 rate | 1.37 m3 | 2.73 m3 | 5.46 m3 |
| L10-11 rate | 28 m3 | 56 m3 | 111 m3 |

If those layers each hold more than about 1.3 m3 (likely for some, as the trench is 2 m2 at its base, but not shown), then against the 33-25 ka rate their emptiness is real. Against the 48 ka rate no realistic dig could show a real absence. The verdict turns on which rate is the right comparison, which is a question about what "present" means.

### Engraved ostrich eggshell (a comparison, not on the robust list)

Using total OES fragments as effort (secondary source, see above):

| Test | Present: engraved / total | Test unit total | Seen | Expected | P(<= seen) |
|---|---|---|---|---|---|
| Klipdrift PCA (lowest unit) vs PAY-PBE | 94 / 2,208 | 282 | 1 | 12.0 | 0.0001 |
| Diepkloof Early HP vs Intermediate + Late HP | 241 / 15,306 | 1,359 | 4 | 21.4 | <0.0001 |
| Apollo 11 HP vs Diepkloof HP | 249 / 17,044 | 4,081 | 2 | 59.6 | <0.0001 |

Here the effort measure is direct (fragments of the same material), so preservation cancels out. The drops are real at fine scale: engraving rates did change between units and between sites. Diepkloof totals marked ">" in the source were used as given, so the Diepkloof rate is an upper bound. This does not test the post-60 ka "disappearance" of engraved OES, because post-Howiesons Poort OES totals were not found.

## Verdict

- **Item 4 (PYS):** not robust as stated. The bead-free pre-60 ka layers with known volume are too small to rule out chance once some preservation loss is allowed, and one of them has a bead. There is a real increase in bead rate, but it sits between about 48 and 33 ka.
- **Items 1-3 (North Africa engravings and OES beads; Horn bone tools):** untested. No effort data were read.
- **Engraved OES:** within-sequence rate changes are real given fragment counts. Real changes in rate do exist in this record, so P18's "false flicker" verdict cannot be applied wholesale.

## How much rests on summaries

- PYS volumes: table read. PYS bead counts: text of a submitted manuscript, not the published tables. The zeros are inferred.
- Engraved OES: a table read, but a secondary compilation.
- The robust-absence wording: full text read.
- No count was invented. Every gap is marked missing in the data notes.

## Next steps

1. Get Shipton et al. 2021 Table 3 (published version) for per-layer volume and lithic counts in L12-14 and L17-19. That finishes item 4.
2. Read the published tables of d'Errico et al. 2020 to confirm the bead counts.
3. Read Barton et al. 2025 (JRAI) for Moroccan site volumes and lithic totals, to test items 1 and 2.
4. Compile Horn sites (e.g. Porc-Epic, Mochena Borago, Goda Buticha) with volumes and bone counts, to test item 3.
