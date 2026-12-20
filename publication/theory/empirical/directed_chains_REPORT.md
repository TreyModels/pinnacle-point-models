# Directed Paleolithic Chaîne Opératoire / Cognigram Bottleneck Analysis

Exact minimum-bottleneck solver (`b*`) verified identically by monotone fixed-point binary search and exhaustive Dijkstra search across 6 published Paleolithic technologies, 3 scaffolding regimes, and 1,000 random phase-weight draws (`Uniform{1,2,3}`, seed `20261220`).

## Summary Table (Uniform & Cognigram-Weighted Phases)

| Technology | Age (ka) | Regime | Nominal (unif) | `b*` (unif) | Reduction | `V=5` space drop (`log10`) | Nominal (cogni) | `b*` (cogni) | MC `b*` median [5%, 95%] |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| Oldowan flake | 2600 | `disjoint` | 2 | **2** | 0.0% | 0.00 | 2 | **2** | 4.0 [2.0, 6.0] |
| Oldowan flake | 2600 | `lithic_fire_only` | 2 | **2** | 0.0% | 0.00 | 2 | **2** | 4.0 [2.0, 6.0] |
| Oldowan flake | 2600 | `full_hidalgo` | 2 | **2** | 0.0% | 0.00 | 2 | **2** | 4.0 [2.0, 6.0] |
| Schoningen wooden spear | 300 | `disjoint` | 5 | **5** | 0.0% | 0.00 | 5 | **5** | 10.0 [7.0, 13.0] |
| Schoningen wooden spear | 300 | `lithic_fire_only` | 5 | **3** | 40.0% | 1.40 | 5 | **3** | 6.0 [4.0, 8.0] |
| Schoningen wooden spear | 300 | `full_hidalgo` | 5 | **3** | 40.0% | 1.40 | 5 | **3** | 5.0 [4.0, 7.0] |
| PP5-6 heat-treated microlith | 71 | `disjoint` | 5 | **5** | 0.0% | 0.00 | 7 | **7** | 10.0 [7.0, 13.0] |
| PP5-6 heat-treated microlith | 71 | `lithic_fire_only` | 5 | **3** | 40.0% | 1.40 | 7 | **5** | 6.0 [4.0, 8.0] |
| PP5-6 heat-treated microlith | 71 | `full_hidalgo` | 5 | **3** | 40.0% | 1.40 | 7 | **5** | 6.0 [4.0, 8.0] |
| Sibudu compound adhesive | 70 | `disjoint` | 5 | **5** | 0.0% | 0.00 | 6 | **6** | 10.0 [7.0, 13.0] |
| Sibudu compound adhesive | 70 | `lithic_fire_only` | 5 | **4** | 20.0% | 0.70 | 6 | **5** | 8.0 [5.0, 11.0] |
| Sibudu compound adhesive | 70 | `full_hidalgo` | 5 | **2** | 60.0% | 2.10 | 6 | **3** | 5.0 [3.0, 6.0] |
| MSA hafted stone-tipped spear | 70 | `disjoint` | 14 | **14** | 0.0% | 0.00 | 16 | **16** | 28.0 [22.9, 33.0] |
| MSA hafted stone-tipped spear | 70 | `lithic_fire_only` | 14 | **10** | 28.6% | 2.80 | 16 | **12** | 20.0 [16.0, 24.0] |
| MSA hafted stone-tipped spear | 70 | `full_hidalgo` | 14 | **3** | 78.6% | 7.69 | 16 | **3** | 6.0 [4.0, 7.0] |
| MSA bow-and-arrow set | 64 | `disjoint` | 19 | **19** | 0.0% | 0.00 | 25 | **25** | 38.0 [32.0, 44.0] |
| MSA bow-and-arrow set | 64 | `lithic_fire_only` | 19 | **14** | 26.3% | 3.49 | 25 | **18** | 28.0 [23.0, 33.0] |
| MSA bow-and-arrow set | 64 | `full_hidalgo` | 19 | **3** | 84.2% | 11.18 | 25 | **5** | 6.0 [5.0, 8.0] |
