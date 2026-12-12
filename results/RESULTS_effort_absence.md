# Effort-conditioned absence: are the "robust absences" real gaps?

12 Dec 2026. Branch `shell-pass1`. Asked for in `docs/brainstorm/2026-12-12-mechanism-review.md` section 8.3 item 1 (method in section 5.3).

## Short answer

- **Panga ya Saidi beads: not shown to be a real gap.** No shell beads, and no marine shell of any kind, were found in Layers 17 to 19 (about 78 to 73 ka). Whether that zero means anything depends on which rate you expect. At the bead rate of the earliest bead-bearing layers (15 and 16), the zero would only be significant if more than **8.2 m³** had been dug in Layers 17 to 19. No layer at the site is that large (published layer volumes run 0.5 to 2.3 m³). At the rich rate of Layers 8 to 11, half a cubic metre would do. The volume dug in Layers 17 to 19 is not in any open source, so the test cannot be closed. Also, beads track marine shell in general: the lower layers have no shell at all. So the absence is of coastal material, not of ornament as such.
- **Engraved ostrich eggshell: the spatial and onset gaps are real.** Once you count eggshell fragments, Apollo 11 has far fewer engraved pieces than Diepkloof or Klipdrift would predict (2 seen in 4,081 fragments, about 43 expected; chance below 1 in 10^13). The first Howiesons Poort layers at Diepkloof and Klipdrift are also real lows, not small samples. This supports the mosaic reading in section 5.2.
- **The disappearance after about 60 ka: untestable from what I could read.** The post-HP eggshell fragment counts are in Texier et al. (2013) and Henshilwood et al. (2014), which I could not open. The bar is low: a post-HP layer with zero engraved pieces is a real gap if it holds at least about **283** eggshell fragments (at the Diepkloof Late HP rate).
- **The other items on the list** (North African engravings, North African shaped eggshell beads, Horn bone tools, Blombos beads): no layer-level counts with volumes or find totals read. Missing.

So: of the d'Errico absences I could test, the spatial ones survive the effort correction. The one "stop and restart in time at one site" case I could test, Panga ya Saidi, does not yet survive. That matches section 5.2: the robust absences are mostly gaps in space, not flicker in time.

## The sampling model

For a trait seen at rate r per unit of effort in reference layers, the chance of zero finds in a layer with effort E is exp(-rE). I put uncertainty on r with a Jeffreys prior: r ~ Gamma(k + 0.5, E_ref) for a count k in reference effort E_ref. Then P(0 | E) = (E_ref / (E_ref + E))^(k + 0.5). For eggshell, effort is the number of eggshell fragments and the model is beta-binomial (rate ~ Beta(k + 0.5, n - k + 0.5)). A gap is called real if the chance of seeing so few is below 0.05.

Code: `scripts/shell_tide_effort_pass1.py`. Data: `results/effort_absence/trait_counts.csv`. Output: `results/effort_absence/pass1_numbers.json`.

## Case 1: Panga ya Saidi shell beads

Data (Faulkner et al. 2021, Tables 1 and 2, read in full). The bead proxy is the Conidae row: naturally perforated cone-shell spires, which Faulkner et al. treat as collected for use as beads. Disc beads (n = 41) were left out of their tables.

| Layer | Age (ka) | Conidae (bead proxy) | Any marine shell (NISP) | Volume dug (m³) |
|---|---|---|---|---|
| 8 | 25 | 3 | 6 | 1.38 |
| 9 | 33 | 15 | 16 | 2.03 |
| 10 | about 40 | 29 | 29 | 2.30 |
| 11 | 48.5 | 1 | 14 | 2.06 |
| 12 to 14 | 58 to 51 | 0 | 0 | **missing** |
| 15 | 62 | 0 | 3 | 0.50 |
| 16 | 67 | 1 | 1 | 0.79 |
| 17 to 19 | 78 to 73 | 0 | 0 | **missing** |

The marine shell column is my sum of the rows Faulkner et al. mark as marine (plus "indeterminate marine") in Table 1. Barnacles and freshwater shells are left out.

| Expected rate taken from | Rate per m³ | Zero in 17 to 19 is significant only if dug volume is at least | P(zero) if 1 m³ dug | P(zero) if 2 m³ dug |
|---|---|---|---|---|
| Beads, Layers 15 to 16 (1 in 1.29 m³) | 0.78 | 8.2 m³ | 0.42 | 0.25 |
| Beads, Layers 8 to 11 (48 in 7.77 m³) | 6.2 | 0.5 m³ | 0.003 | under 0.001 |
| Any marine shell, Layers 15 to 16 (4 in 1.29 m³) | 3.1 | 1.2 m³ | 0.08 | 0.015 |

What to take from it:

1. The fair comparison for "before the first beads" is the earliest bead rate, not the peak. On that rate the zero below Layer 16 is expected. A real gap would need far more digging than any one layer here has had.
2. The case for a real gap rests on assuming the Layer 8 to 11 rate applied at 75 ka. That assumes what is being tested.
3. The lower layers lack all marine shell, not only beads. Beads at this site arrive with shell transport from the coast. The question becomes why no coastal material reached the site in MIS 5, which is a question about mobility or site use, not about symbolic capacity.
4. One discrepancy to flag. The review (section 5.2) reports the d'Errico group as saying there are no shell beads at Panga ya Saidi before about 60 ka. Shipton et al. (2018) and Faulkner et al. (2021) both put the first bead, a *Conus* spire, in Layer 16 at about 67 to 63 ka. I did not read the JRAI paper itself, so the review's paraphrase may be loose.
5. Shipton et al. (2018, SI Fig. 19) also shows a coral marine manuport in Layer 19. So marine items were not wholly absent in MIS 5. I read this from a figure, not a table.

**To close this case** one needs the volumes dug in Layers 12 to 14 and 17 to 19. They exist (the excavators counted 10-litre buckets, per Miller et al. 2026), but are not in any open paper I found. Likely places: Shipton et al. 2021 *JHE* or d'Errico et al. 2020 *JHE* (both closed to me). If Layers 17 to 19 together had under 1.2 m³ dug, the zero is not significant at any rate except the Layer 8 to 11 peak. If they had over 8.2 m³, it is significant at every rate tried.

## Case 2: engraved ostrich eggshell (Howiesons Poort)

Data: Table 1 of the 2026 PLoS ONE paper "Earliest geometries" (PMC12893581), which compiles counts from Texier et al. and Henshilwood et al. I read that table. I did not read the original tables, so this is a **secondary compilation**. Some Diepkloof fragment totals are given only as lower bounds (for example "> 4767"). I used only the exact counts as references.

| Test | Seen | Fragments | Expected at reference rate | P(this few or fewer) | Verdict |
|---|---|---|---|---|---|
| Apollo 11 HP vs Diepkloof Late HP (112 / 10,539) | 2 | 4,081 | 43 | 5 × 10^-14 | real gap |
| Apollo 11 HP vs Klipdrift all HP (95 / 2,490) | 2 | 4,081 | 156 | 3 × 10^-38 | real gap |
| Diepkloof Early HP vs Diepkloof Late HP | 4 | 1,359 | 14 | 0.002 | real low |
| Klipdrift PCA (base) vs Klipdrift PBE to PAY | 1 | 282 | 12 | 0.0001 | real low |

Fragments needed for a post-HP zero to count as a real gap (P below 0.05):

| Reference rate | Eggshell fragments needed |
|---|---|
| Diepkloof Late HP (1.1%) | 283 |
| Diepkloof Early HP (0.3%) | 1,284 |
| Klipdrift PCA (0.35%) | 1,795 |

Caveat: sites may count fragments differently (size cut-offs, sieving), and Apollo 11 was dug decades earlier than the other two. A difference in recovery could inflate the Apollo 11 denominator. Even so, a 20-fold gap is hard to explain by counting rules alone.

## Case 3: items not tested

| Claimed absence | What the test needs | Status |
|---|---|---|
| No engravings in North African MSA | per-layer counts of ochre, bone and stone pieces that could carry engraving, by site | missing; not read |
| No shaped ostrich eggshell beads in North Africa until the Holocene | eggshell fragment counts per MSA layer | missing; not read |
| Almost no bone tools in the Horn | bone NISP per layer and volume | missing; not read |
| Blombos *Nassarius* beads (M1, M2 upper; none in M3) | bead counts per phase (d'Errico et al. 2005; Vanhaeren et al. 2013) and volume per phase | missing; both papers closed to me. Discamps and Henshilwood 2015 (open) gives fauna for the Still Bay only |
| Diepkloof and Klipdrift eggshell engraving ends about 60 ka | post-HP eggshell fragment counts | missing (see Case 2) |

## Sources and how each was read

| Source | Used for | Read |
|---|---|---|
| Faulkner et al. 2021, *PLoS ONE* 16: e0256761 | PYS NISP, MNI and layer volumes (Tables 1 and 2); text on shell-free layers | **tables read** (Europe PMC XML) |
| Shipton et al. 2018, *Nat. Commun.* (doi 10.1038/s41467-018-04057-3) | first bead in Layer 16; Layer 9 *Conus* beads (n = 13); Layer 8 eggshell beads (n = 70); SI Fig. 19 presence by layer; trench size | text and SI read; bead layer pattern from a **figure** |
| Miller et al. 2026, *PLoS ONE* (PMC13189332) | buckets counted per layer (Layers 1 to 8 only) | text read |
| "Earliest geometries", 2026, *PLoS ONE* (PMC12893581) | engraved and total eggshell by layer, Diepkloof, Klipdrift, Apollo 11 | **table read** (secondary compilation) |
| Texier et al. 2010 *PNAS*, 2013 *JAS*; Henshilwood et al. 2014 *JHE* | original eggshell tables; post-HP counts | not read |
| d'Errico et al. 2020 *JHE*; Shipton et al. 2021 *JHE* | PYS bead counts by layer; lower-layer volumes | not read (closed) |
| d'Errico, Colagè, Straffon, Bender 2026 *JRAI* | the list of claimed absences | not read; taken from the review's section 5.2 |
| d'Errico et al. 2005 *JHE*; Vanhaeren et al. 2013 *JHE* | Blombos beads | not read (closed) |
