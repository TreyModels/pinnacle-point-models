# Prospective Protocol: Directed Paleolithic Chaîne Opératoire / Cognigram Bottleneck Analysis (v1)

**Frozen before execution.** Complements the unordered presence-absence reanalysis of Paige & Perreault (2024) (`empirical/protocol.md`) by applying the exact minimum-bottleneck solver (`b*`) to **directed prerequisite operational graphs** encoded from published Paleolithic *chaînes opératoires* and cognigrams.

## Published Sources Encoded

1. **Oldowan Flake** (~2.6 Ma): Haidle (2010, *Current Anthropology* 51(S1)); Paige & Perreault (2024, *PNAS*).
2. **Schöningen Wooden Throwing Spear** (~300 ka): Haidle (2010, *Current Anthropology* 51(S1)).
3. **Heat-Treated Silcrete Microlith** (Pinnacle Point PP5–6, ~71 ka): Brown et al. (2009, *Science* 325); Brown et al. (2012, *Nature* 491).
4. **Sibudu Compound Adhesive** (~70 ka): Wadley, Hodgskiss & Grant (2009, *PNAS* 106); Wadley (2010, *Current Anthropology* 51(S1)).
5. **Hafted MSA Stone-Tipped Spear** (~70–100 ka): Lombard (2005, *JHE*); Wadley et al. (2009, *PNAS*); Haidle (2010, *CA*).
6. **MSA Bow-and-Arrow Set (Technological Symbiosis)** (~64 ka, Sibudu): Lombard & Haidle (2012, *Cambridge Archaeological Journal* 22(2)).
7. **Intermediate Organic/Lithic Stepping-Stone Crafts:** Oldowan flake/scraper, controlled hearth/fire (Wonderwerk/Gesher Benot Ya'aqov), ochre pigment kit (Pinnacle Point 164 ka / Blombos 100 ka), simple wooden spear/digging stick (Schöningen 300 ka), 3-ply fibre cordage/snare (Abri du Maras, Hardy et al. 2020), standalone heat-treated microlith (PP5–6), standalone compound adhesive (Sibudu).

## Exact Solver & Regimes

- Each technology $j$ is a directed acyclic prerequisite set of operational phases $R_j$ (indivisible cognigram phases, Haidle 2010; Lombard & Haidle 2012) plus assembly cost $e_j$ (0 for single-part tools; 1 for composite assembly/hafting; +1 for symbiotic bow-arrow calibration).
- Exact minimum-bottleneck barrier $b^*(j) = \min_{\Gamma} \max_{k \in \Gamma} \Delta(k, M_k)$ solved via monotone fixed-point binary search AND independently verified against exhaustive Dijkstra/priority-queue search over mastery states.
- Three scaffolding regimes:
  1. `disjoint`: no intermediate stepping-stone crafts (each target learned from scratch).
  2. `lithic_fire_only`: only lithic and fire stepping-stone crafts accessible (organic cordage, wood, ochre-binder crafts omitted).
  3. `full_hidalgo`: all documented lithic, fire, and organic stepping-stone crafts accessible.
- Three phase-weighting sensitivity schemes:
  1. `uniform`: $d_u = 1$ per operational phase.
  2. `cognigram_weighted`: $d_u = 2$ for indivisible multi-variable thermal/chemical/mechanical phases (`thermal_sand_bath_annealing`, `thermal_mixing_curing`, `stave_tillering_nocking`, `prepared_core_bladelet_flaking`, `cord_twisting`, `bow_arrow_calibration`), $d_u = 1$ otherwise.
  3. `monte_carlo_1000`: 1,000 random phase-weight draws $d_u \sim \text{Uniform}\{1, 2, 3\}$ (fixed seed `20261220`) to verify that the collapse of $b^*$ under Hidalgo scaffolding is structural and insensitive to arbitrary unit-weight choices.

## Limitations Stated Upfront

Operational-phase counts are structural codings of published *chaînes opératoires* and cognigrams, not direct measurements of Pleistocene learning trials or cognitive branching factors $V$. This analysis tests **structural accessibility**, not historical contact or empirical retention rates.
