# Shell-tide pass 1: shore levels fixed before the counts

Written and committed on 12 Dec 2026, before the per-layer counts were compiled. The table is `shore_levels.csv`.

## Rule

- **LOW_ONLY**: lives mainly in the lowest intertidal band (cochlear/argenvillei zone) or the shallow subtidal. On this coast it is reached on foot mainly at spring low tides.
- **LOW_MID**: densest low, but its upper edge is reachable on most low tides.
- **MID**, **MID_HIGH**: reachable on most days.
- **SANDY**: *Donax serra*. Not a rocky shore level. Left out of the rocky-shore share.
- **UNASSIGNED**: no ecology source read, or not identified to species.

## The shares, fixed now

- **Strict share** (the main test) = MNI of LOW_ONLY taxa / MNI of all rocky-shore food taxa (every row except SANDY, including UNASSIGNED).
- **Broad share** = (LOW_ONLY + LOW_MID) / same denominator.
- **Strict without *Turbo***: *Turbo sarmaticus* young live higher on the shore and its operculum survives transport and burial better than most shells, so it gets its own sensitivity run.
- UNASSIGNED rows stay in the denominator. This biases shares down, the same way in every layer.

## Honest notes

- Most placements rest on secondary sources (Wikipedia pages that cite Branch et al., *Two Oceans*; SeaLifeBase; SANBI) or search summaries. The primary source, Branch (1971) *Zoologica Africana* 6: 1 to 38, was not reachable from this network (UCT repository timed out; AJOL refused). The `how_read` column says which.
- One per-layer table (Wurz et al. 2022, Klasies River) was opened while I was looking for ecology sources, before this file was written. No other count table had been read.
