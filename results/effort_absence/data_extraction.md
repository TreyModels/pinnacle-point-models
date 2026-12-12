# Excavation-effort data for d'Errico et al. 2026 "robust absences"

Compiled 2026-12-12. Rule: numbers come only from a table or explicit sentence that was actually read. MISSING = not found in anything read. Raw extracted text is in the extraction notes (raw text not committed).

Source keys (full list in the source table at the end):
- **S18** Shipton et al. 2018 Nat Commun 9:1832 (main text + SI pdf)
- **F21** Faulkner, Miller et al. 2021 PLoS ONE 16:e0256761 (it is Faulkner, not Roberts)
- **D20** d'Errico et al. 2020 JHE 141:102737. **Only the submitted manuscript (V0)** was read, not the published version.
- **SH21** Shipton et al. 2021 JHE 153:102954 (accepted manuscript)
- **JRAI26** d'Errico, Colagè, Straffon & Bender 2026 JRAI 32(S2):50-82
- **EG26** PLoS ONE 2026 e0338509 "Earliest geometries" (secondary compilation)
- **T10** Texier et al. 2010 PNAS 107:6180

---

## 0. How JRAI26 phrases the robust-absence list (TABLE/TEXT READ, full PDF, p. 21, Discussion)

Read level: full text (CC-BY PDF from the Bergen/NVA repository). Verbatim text is in the raw extraction notes (not committed). Paraphrase: part of the uneven pattern comes from archaeological visibility and excavation history, but "other absences are robust." The paper gives four examples:
1. North Africa: no deliberate engravings, despite numerous well-excavated MSA sites.
2. Fully shaped ostrich eggshell (OES) beads appear after c. 55 ka in eastern and southern Africa, but are absent from North Africa until the Holocene.
3. MSA sites in the Horn of Africa yield virtually no bone tools.
4. Well-excavated Kenyan sites such as Panga ya Saidi produce no shell beads before c. 60 ka, despite abundant beads in later layers.

Engraved OES (Diepkloof/Klipdrift) is **not** on this list. That data (section 2) is a positive-presence comparator, not one of the stated absences. A grep for "absen" found no other robust-absence list or table in the paper.

**Tension to flag:** S18 (text) says "The earliest bead, a Conus sp. shell spire, occurs in Layer 16 which dates from between ~67–63 ka". D20 (V0 text) also reports one puka (Conus spire) shell in Layer 16, "bracketed by dates of 67 ka – 61.5 ka". However, D20 treats it with a caveat, and the D20 abstract says innovations are "evident by 67 ka". So the JRAI26 "no shell beads before c. 60 ka" claim sets aside a single Layer 16 specimen.

---

## 1. Panga ya Saidi (Kenya), priority 1

### 1a. Per-layer table

Volume (m3) comes from F21 Table 1/Table 2, row "Layer volume (m3)". It covers all trenches (Trenches 1, 3–8, excavated 2010–2017; F21 Methods). F21 only lists the 12 layers that contained shell, so volumes for Layers 7, 12, 13, 14, 17, 18 and 19 are MISSING.

Shell-bead and OES columns come from D20 V0 text. Counts are per layer only where the text gives them.

| Layer | Age | Volume m3 [F21 T1] | Lithics (count) | Conus spire / puka beads | OES beads | Perforated marine gastropods | Manufactured disc/tubular shell beads | Conidae NISP [F21 T1]† | Total aquatic shell NISP [F21 T1] |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.45 ka [F21 T1 age row]‡ | 0.94 | MISSING | 0 implied (D20: Conus beads only in L16, L10, L8–9) | in "Layers 2–4: 5" group only | 1 Volvarina, attributed "Layers 1–2" [D20 text] | 38 in Layers 1–4, total [D20 text] | – | 287 |
| 2 | 1.2 ka [F21]‡ | 0.91 | MISSING | 0 implied | part of L2–4 = 5 [D20 text] | 1 Cypraea moneta [D20 text] (+ Volvarina L1–2) | part of L1–4 = 38 | – | 241 |
| 3 | MISSING (F21 text: "Layer 3 (1 kya…)") | 1.28 | MISSING | 0 implied | part of L2–4 = 5 | 1 Cypraea annulus [D20 text] | part of L1–4 = 38 | – | 192 |
| 4 | 8 ka [F21]‡ | 1.35 | MISSING | 0 implied | part of L2–4 = 5 | 1 Volvarina [D20 text] | part of L1–4 = 38 | – | 789 |
| 5 | 14.5 ka [F21]‡ | 1.52 | MISSING | 0 implied | part of "a dozen from Layers 5–6" [D20 text] | 0 implied | 2 (one possibly unfinished) [D20 text] | – | 526 |
| 6 | MISSING | 1.60 | MISSING | 0 implied | part of "a dozen" L5–6 | 0 implied | 0 implied | ambiguous† | 71 |
| 7 | in S18 SI T7 "Layers 7–8": 28.7–23.5 ka (68.2%) | MISSING (no shell, so not in F21) | MISSING | 0 implied | "large majority" in L7–8 [D20 text] | 0 implied | 0 implied | – | 0 [F21 text: no shell in L7] |
| 8 | 25 ka [F21]‡; S18 text "~25 ka (Layer 8, n = 70)" | 1.38 | MISSING | L8+L9 together = 17 [D20 text] | **70** [S18 main text] | 0 implied | 0 | ambiguous† | 7 |
| 9 | 33 ka [F21]‡; S18 SI T7 40.8–31.05 ka (68.2%) | 2.03 | MISSING | L8+L9 = 17 [D20]; "at ~33 ka (Layer 9) … Conus shell spires (n = 13)" [S18 text] | **1** (the lowest OES bead at the site) [D20 text] | 0 | 0 | 15 | 17 |
| 10 | S18 SI T7 48.45–43.85 ka (68.2%) | 2.30 | MISSING | **1** [D20 text] | 0 implied (lowest OES bead is in L9) | 0 | 0 | 29 | 30 |
| 11 | 48.5 ka [F21]‡; S18 SI T7 49.55–47.7 ka | 2.06 | MISSING | 0 implied | 0 | **1** Volvarina [D20 text] | 0 | – | 15 |
| 12 | S18 SI T7 53.85–49.1 ka | MISSING | MISSING | 0 implied | 0 | 0 | 0 | – | 0 [F21 text: no shell L12–14] |
| 13 | S18 SI T7 61.25–54.5 ka | MISSING | MISSING | 0 implied | 0 | 0 | 0 | – | 0 |
| 14 | MISSING (not in S18 SI T7) | MISSING | MISSING | 0 implied | 0 | 0 | 0 | – | 0 |
| 15 | 62 ka [F21]‡; S18 SI T7 65.0–58.75 ka | 0.50 | MISSING | 0 (F21: one *unmodified* Conus cf. geographus, so not a bead) | 0 | 0 | 0 | 1 | 3 |
| 16 | 67 ka [F21]‡; S18 SI T7 68.9–61.65 ka; S18 text "~67–63 ka" | 0.79 | MISSING | **1** (the "earliest bead" [S18]; puka with possible grinding/polish [D20]) | 0 | 0 | 0 | 1 | 1 |
| 17 | S18 SI T7 76.6–69.15 ka | MISSING | MISSING | 0 implied | 0 | 0 | 0 | – | 0 |
| 18 | S18 SI T7 80.7–72.15 ka | MISSING | MISSING | 0 implied | 0 | 0 | 0 | – | 0 |
| 19 | MISSING | MISSING | MISSING | 0 implied | 0 | 0 | 0 | – | – |

Notes:
- "0 implied" means the D20 text assigns all specimens of that type to other layers. Treat these as derived zeros, not counts read off a table.
- † F21 Table 1 Conidae row reads "1 3 15 29 1 1 | 50" in the text extraction, which loses empty cells. I placed L9 = 15, L10 = 29, L15 = 1 and L16 = 1 because each matches F21's stated densities: 29/2.30 = 12.6 (F21 text "Layer 10, 12.6 NISP/m3"), 15/2.03 = 7.4 (text "7.4–12.6"), and F21 text names single specimens in L15 and L16. The remaining "1" and "3" sit in two of Layers 5/6/8 and cannot be placed. Conidae NISP includes unmodified shells and is not a bead count.
- ‡ The F21 table "Age BP (kya)" row has 9 values for 12 columns. I mapped them to L1, 2, 4, 5, 8, 9, 11, 15, 16 using F21 text statements (L4 8 kya, L9 33, L11 48, L15 62, L16 67). That mapping is my inference.
- S18 SI Table 7 gives modelled durations (68.2% and 95.4%). Only the 68.2% bounds are shown above. The 95.4% values are in the raw extraction notes (not committed).
- Volume check: total-NISP/volume reproduces F21's stated densities for L4 (789/1.35 = 584 vs 585.5), L10, L15 and L16. It does **not** reproduce L1 (287/0.94 = 305 vs stated 319.8) or L3 (192/1.28 = 150 vs 159.0). This is a small internal inconsistency in F21.

### 1b. Whole-site totals and effort context (text read)
- Lithics: "46,434 lithic artifacts weighing 101.45 kg" across Trenches 1 and 3–8. The flaked assemblage attributed to the 19 layers is 44,920 [SH21 text, §3.2]. **Per-layer lithic counts and volumes are in SH21 Table 3, which is not in the accepted manuscript I could get → MISSING.** SH21 text: lithic density peaks in Layers 19–18, 14, 12–11 and 8–7, with troughs in 17–16 and 2–1. SH21 measured volume by counting 10 L buckets per context.
- S18 (earlier, Trenches 1/3/4 only): ">30,000 knapped stone artifacts"; 88 OES beads; 27 marine shell beads; 17 ocher fragments; 8 worked bone [S18 main text]. S18 SI Fig. 19 gives beads n = 223, but only as a figure, so it was not read as a table. Excavated volume was "recorded for each context" [S18 Methods], but no per-layer volume table is in S18 or its SI. Trench was 3.5 × 2 m at the top, stepping to 2 × 1 m at the base, 3 m deep [S18].
- S18 SI Table 9 (flakes and flaked pieces with weights): N = 281 for Layers 15 & 16 and N = 153 for Layer 17. These are subsample sizes, not total lithic counts. SI Table 8 raw materials: Layers 15 & 16, chert 38 / quartz 224 / limestone 21; Layer 17, chert 26 / quartz 13 / limestone 115.
- D20 V0: 88 OES beads in total; 40 manufactured shell beads plus 1 possible unfinished; 5 perforated marine gastropods; Conus beads ≥19 (1 in L16 + 1 in L10 + 17 in L8–9).
- F21 excluded 41 disc/circular shell beads from its NISP.
- QSR 2023 (Prendergast/Shipton faunal paper, accepted manuscript read) gives lithic and faunal density in g per litre by layer, but only in Fig. 3, so no numbers were read.

**Usable effort test right now:** F21 volumes exist for L15 (0.50 m3) and L16 (0.79 m3). That is 1.29 m3 for the pre-60 ka bead-bearing interval, against 1.38–2.30 m3 per layer in L8–L11. Volumes for the beadless older layers (L17–19, and L12–14) are MISSING. They would need SH21 Table 3, which is in the published version only.

---

## 2. Engraved ostrich eggshell (EOES): Diepkloof and Klipdrift (priority 2)

Taken from EG26 Table 1 (table read). EG26 compiled it from Texier et al. 2013 JAS (Diepkloof), Henshilwood et al. 2014 **J Archaeol Sci** 45:284–303 (Klipdrift; it is JAS, not JHE), and Ossendorf & Vogelsang 2023 / Vogelsang et al. (Apollo 11). These are **secondary**: the primary tables were not read. Raw text is in the raw extraction notes (not committed).

| Site | Layer / unit | EOES n | Total OES n | % EOES |
|---|---|---|---|---|
| Diepkloof | Early HP | 4 | 1359 | 0.3 |
| Diepkloof | MSA-Jack | 4 | >379 | <1 |
| Diepkloof | Intermediate HP | 129 | >4767 | <2.7 |
| Diepkloof | Late HP | 112 | 10539 | 1 |
| Diepkloof | total | 249 | >17044 | <1.4 |
| Klipdrift | PAY | 5 | 106 | 4.7 |
| Klipdrift | PAZ | 15 | 187 | 8.0 |
| Klipdrift | PBA/PBB | 22 | 1274 | 1.7 |
| Klipdrift | PBC | 23 | 349 | 6.6 |
| Klipdrift | PBD | 25 | 202 | 12.4 |
| Klipdrift | PBE | 4 | 90 | 4.4 |
| Klipdrift | PCA | 1 | 282 | 0.4 |
| Klipdrift | total | 95 | 2490 | 3.8 |
| Apollo 11 | HP | 2 | 4081 | 0.05 |

The column sums check (Klipdrift 95 / 2490; Diepkloof 249 / 17044). Ages given in EG26: Diepkloof 65.9 ± 3.0 to 60.8 ± 2.6 ka; Klipdrift 65.5 ± 4.8 to 59.4 ± 4.6 ka; Apollo 11 63 ± 2 ka.

T10 (PNAS 2010, main text read via PMC HTML) says:
- 270 EOES fragments across 18 stratigraphic units (Governor to Dennis), with most from SUs Frank and Darryl.
- Layer Frank has ">50% (n = 36)" of the hatched-band fragments.
- Minimum number of containers is 25.
- Excavation trench is 16 m long; section is 3.6 m deep.

The count differs from EG26's 249 because EG26 uses the 2013 recount. Per-SU EOES counts are in T10 SI Table S1, which sits behind the PMC download gate and was not read. Per-SU total-OES counts and per-SU volumes: MISSING. The primary Texier 2013 JAS paper is closed access and was not read.

Volume for Diepkloof and Klipdrift: MISSING.

---

## 3. North African MSA engravings / OES beads; Horn bone tools

Nothing was read at table level.
- Barton, Bouzouggar et al. 2025 JRAI "A reappraisal of the Middle to Later Stone Age prehistory of Morocco" (doi 10.1111/1467-9655.14312, OA) is the obvious source for Taforalt, Contrebandiers, Rhafas and Bizmoune effort data. Wiley and the Oxford repository (ORA) both returned 403, so it was **not read**.
- Excavated volumes and lithic counts for Taforalt, Contrebandiers, Bizmoune and Rhafas: MISSING.
- Horn of Africa bone tools (effort per site): MISSING, not searched beyond the JRAI26 statement.

---

## Source table

| Citation | URL / DOI | Used for | READ LEVEL |
|---|---|---|---|
| d'Errico F, Colagè I, Straffon LM, Bender A 2026. The emergence and complexification of symbolic practices in the Homo lineage. JRAI 32(S2):50–82 | 10.1111/1467-9655.70189 (PDF via NVA/BORA) | Robust-absence wording | Full text read (p. 21 passage extracted) |
| Shipton C et al. 2018. 78,000-year-old record… Nat Commun 9:1832 | 10.1038/s41467-018-04057-3 | Ages (SI T6–7), bead firsts, OES L8 n = 70, Conus L9 n = 13, totals, trench size | Main text + SI tables read; per-layer counts only in figures (not read) |
| Faulkner P, Miller JM et al. 2021. 67,000 years of coastal engagement at Panga ya Saidi. PLoS ONE 16:e0256761 | 10.1371/journal.pone.0256761 | **Per-layer excavated volume (m3)**, shell NISP, Conidae | Table read (T1, T2, T3) |
| d'Errico F et al. 2020. Trajectories of cultural innovation… JHE 141:102737 | 10.1016/j.jhevol.2019.102737 | Bead counts by layer | Submitted manuscript V0, text only. Tables 1–3 absent from V0 text; published-version tables not read. Abstract also read via PubMed. |
| Shipton C et al. 2021. The Middle to Later Stone Age transition at Panga ya Saidi. JHE 153:102954 | 10.1016/j.jhevol.2021.102954 (accepted manuscript, figshare 28425320) | Lithic totals, volume method | Text only. Table 3 (per-layer lithics/volume) not in accepted manuscript → MISSING |
| Prendergast/Shipton et al. 2023 QSR 108032 "Small game forgotten…" | 10.1016/j.quascirev.2023.108032 | Lithic density (g/L) | Text read; densities in figure only |
| Martinón-Torres M et al. 2021. Earliest known human burial in Africa. Nature | 10.1038/s41586-021-03457-8 | (not needed for effort) | Not read |
| PLoS ONE 2026. Earliest geometries: a cognitive investigation of HP engraved ostrich eggshells | 10.1371/journal.pone.0338509 | EOES and total OES per layer (Diepkloof, Klipdrift, Apollo 11) | Table read (T1; secondary compilation) |
| Texier P-J et al. 2010. PNAS 107:6180–6185 | 10.1073/pnas.0913047107 (PMC2851956) | EOES n = 270, 18 SUs, Frank n = 36 | Main text read; SI Table S1 not read |
| Texier P-J et al. 2013. J Archaeol Sci 40:3412–3431 | 10.1016/j.jas.2013.02.021 | Primary Diepkloof EOES/OES by unit | Not read (closed); known only via EG26 T1 |
| Henshilwood CS et al. 2014. Klipdrift Shelter… J Archaeol Sci 45:284–303 | 10.1016/j.jas.2014.01.033 | Primary Klipdrift EOES/OES by layer | Not read; known only via EG26 T1 |
| Barton RNE, Bouzouggar A et al. 2025. A reappraisal of the Middle to Later Stone Age prehistory of Morocco. JRAI | 10.1111/1467-9655.14312 | North African effort | Not read (403) |
