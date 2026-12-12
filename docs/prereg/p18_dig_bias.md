# P18 pre-registration: can sampling alone make flickers?

Written 12 Dec 2026, before any run. Branch `p18-dig-bias`. Code: `models/dig/`.

## Question

How often does a trait that was really continuous look like it flickered once it passes through how archaeology samples
the past? How much digging is needed to tell real flickers from sampling ones?

## Sources

Brief web search only. Queries (generic, no project names):

1. "Middle Stone Age southern Cape sites OSL dated sequences number of sites"
2. "Pinnacle Point 5-6 excavated volume stratigraphic aggregates microlith"
3. "Still Bay Howiesons Poort OSL ages relative uncertainty percent southern Africa sites"

I tried to open two pages (a 2008 multi-site Still Bay and Howiesons Poort OSL paper on an ANU repository; a 2025 ASU news
story on the PP5-6 chronology). Both failed: the hosts are outside this container's network allowlist. **No page was
opened.** Search-result snippets mentioned these numbers: PP5-6 has about 135 occupation layers spanning about
110 to 50 ka and 169 OSL samples; individual MSA OSL ages carry about 8 to 12 percent 1-sigma error (e.g. 109 ± 10 ka,
65 ± 8 ka). I use these only to check that the swept ranges cover them. I do not cite them as evidence. Every value
below is therefore an **assumption [A]**, swept over a range.

## Time

Ages 165 to 40 ka in 100-year bins (1,250 bins). Observed records are cut to observed ages 165 to 40 ka.

## True histories (the cultural truth)

The region holds `S_total` site-groups. `S_total = round(n_sites / (1 - drowned_frac))`. The first `n_sites` are dug.
The rest are drowned or destroyed and leave no record, but they count in the truth.

| History | Definition | History parameters [A] |
|---|---|---|
| (a) continuous | In use at every site-group from onset to 40 ka | onset ~ U(110, 160) ka |
| (b) patchy | After onset, each site-group uses it or not. The share in use, f(t), moves: logit f is an AR(1) process with mean logit(f_mean), sd 1.0 and a correlation time. Each site follows a latent AR(1) Gaussian with its own correlation time and uses the trait when it is below the f(t) quantile. At least one site-group in the region is always in use (no loss of knowledge). | onset ~ U(110,160); f_mean ~ U(0.3, 0.8); f correlation time ~ U(2, 20) kyr; site correlation time ~ U(1, 10) kyr |
| (c) true flickers | Base pattern (a) or (b) with equal chance, then K region-wide gaps where no site-group uses it. Gaps lie between onset + 2 kyr and 50 ka, at least 2 kyr apart. | onset ~ U(110,160); K ~ {1,2,3,4}; each gap length ~ U(2, 15) kyr |
| (d) late onset | As (a) with a late onset | onset ~ U(60, 80) ka |

## Sampling pipeline: `dig(history, params, rng)`

Each step is assumed [A]. "Mid" is the baseline. Effort parameters are fixed at mid for the verdict. All other
parameters are drawn from their ranges (uniform, or log-uniform where marked "log").

| Step | Parameter | Range | Mid |
|---|---|---|---|
| Effort | `n_sites` sites dug | 5 to 30 (integer, uniform) | 17 |
| Effort | `layers_med` median layers per site (per-site lognormal sd 0.5) | 5 to 40 (log) | 14 |
| Effort | `vol_med` median excavated m³ per layer | 0.05 to 2 (log) | 0.32 |
| Volume | `vol_sdlog` lognormal sd of volume per layer | 0.5 to 1.5 | 1.0 |
| Density | `dens_med` diagnostic pieces per m³ when in full use | 0.5 to 50 (log) | 5 |
| Density | `dens_sdlog` layer-to-layer lognormal sd of density | 0.5 to 1.5 | 1.0 |
| Detection | `k_min` pieces needed to recognise the trait in a layer | {1, 2, 3} | 2 |
| Dating | `date_err` 1-sigma error as share of age | 0.05 to 0.20 (log) | 0.10 |
| Dating | `date_sys` share of error variance shared within a site | 0 to 0.7 | 0.35 |
| Dating | `frac_dated` share of layers directly dated (rest interpolated in stratigraphic order) | 0.2 to 1.0 | 0.6 |
| Preservation | `pres_tau` e-folding (kyr) of artefact preservation, factor exp(-(age-40)/tau) | 50 to 1000 (log) | 224 |
| Preservation | `loss_tau` e-folding (kyr) of whole-layer survival | 100 to 2000 (log) | 447 |
| Occupation | `occ_on` mean occupied spell (kyr, exponential) | 1 to 10 (log) | 3.2 |
| Occupation | `occ_off` mean empty spell (kyr, exponential) | 1 to 30 (log) | 5.5 |
| Coast | `coastal_frac` share of dug sites that are coastal caves | 0.3 to 0.9 | 0.6 |
| Coast | `sea_thresh` sea level (m) below which the coast is far from the caves | -80 to -40 | -60 |
| Coast | `low_sea_occ` chance a coastal cave stays usable in a 1-kyr block of low sea | 0 to 0.5 | 0.25 |
| Coast | `wash_prob` chance a coastal site loses all deposits older than the last interglacial highstand (sea above 0 m, about 128 to 118 ka) | 0 to 0.5 | 0.25 |
| Coast | `drowned_frac` share of the region's site-groups drowned or destroyed (never dug) | 0 to 0.6 | 0.3 |

Mechanics (my calls, all [A]):

- **Sea level** is a hand-drawn piecewise-linear curve of the usual glacial shape (MIS 6 low near -120 m at 138 ka, MIS 5e
  high about +6 m at 124 ka, MIS 5 a-d swings, MIS 4 low near -90 m, MIS 3 near -70 m). Not data. Points are in code.
- **Occupation:** each site alternates occupied and empty spells. Coastal sites are further masked in low-sea blocks.
- **Layers:** a site's occupied bins are split into `L` contiguous layers at random breakpoints (time-averaging).
  A layer's true age is the mean age of its occupied bins; its use share `u` is the mean use over those bins.
- **Loss:** each layer survives with chance exp(-(age-40)/loss_tau); washout as above.
- **Detection:** count ~ Poisson(dens × V × u × pres). The layer is "positive" if count ≥ k_min.
  No false positives and no mixing between layers. This makes sampling gaps easier to produce, so it is conservative
  toward the sampling objection.
- **Dating:** directly dated layers get age × (1 + date_err × z), z mixing a site-level and a layer-level normal by
  `date_sys`. Undated layers are interpolated in stratigraphic order (nearest date at the ends). Observed ages within a
  site are then sorted to respect stratigraphic order.

## Measures

- **Apparent gap (primary):** after the oldest positive layer, sort all positive layer dates. A gap is an interval
  between consecutive positive dates of at least G = 5 kyr that contains at least one negative layer dated inside it
  (absence attested). Secondary definitions, reported but not used for the verdict: (S1) no negative layer needed;
  (S2) at least 3 negative layers from at least 2 sites inside.
- **Signor-Lipps:** first seen minus true onset.
- **Four dates per trait.** Bias = observed age minus true age, in kyr (negative = observed too young).
  - *Possible:* true = onset. Observed = first seen pushed back by a Strauss-Sadler 95 percent range extension,
    R × (0.05^(-1/(n-1)) - 1), with n positive layers spanning R kyr (n ≥ 2).
  - *First seen:* true = onset. Observed = oldest positive date.
  - *Last gap:* true = end (younger edge) of the last true period of at least 5 kyr after onset in which no site-group in the
    region uses it; if none, the onset. Observed = younger edge of the last apparent gap (primary); if none, first seen.
  - *Common:* in 5-kyr windows, the share of sites with any use (true: all site-groups, from the history) or any positive
    layer (observed: well-dug sites only, total volume ≥ the median site, at least 2 such sites with layers in the window).
    Common = older edge of the first window after which the share is above 0.5 in every later window with data. Undefined
    if never.

## Discrimination

Continuous (half (a), half (b)) against (c). L2 logistic regression on summary features of the observed record:
gap counts and lengths under all three definitions, positive and negative layer counts, share negative after first seen,
sites with positives, within-site present-absent-present flips, the number of sites with negative but no positive layers
in the worst 5-kyr window, and an "absence evidence" score (sum over negatives inside each gap of the expected count if the
trait were present, using density estimated from positive layers; max over gaps). Train 1,500 records per class, test on
a fresh 1,500 per class, at each effort cell: sites {5, 10, 17, 30, 50, 80} × volume multiplier {0.25, 1, 4, 16} of mid,
with layers at mid. Other parameters drawn from their ranges. A correct-call rate of 80 percent (balanced accuracy) is the
target. Also a slice over dating error at mid effort.

## Pass and fail rules (as given; fixed now)

Primary statistic: P2 = share of sampled records with **at least two apparent region-wide gaps of 5,000 years or more**
(primary gap definition), at **mid-range digging effort** (sites 17, layers 14, volume 0.32 m³), other sampling
parameters drawn from their ranges, 4,000 records per history.

- If history (a) **or** (b) gives P2 **over 20 percent**: report "flickers cannot be inferred from presence or absence at
  current effort". That is a fail for the flicker premise as usually argued.
- If **both** (a) and (b) give P2 **under 5 percent**: report the flicker premise as robust to sampling.
- Otherwise: unresolved. Say so, and give the effort needed to resolve it (the effort where P2 for both continuous
  histories falls under 5 percent, and the effort giving 80 percent correct calls).

Secondary, reported but not deciding: the same at all-mid baseline parameters; secondary gap definitions.

## Sensitivity

- One at a time: each sampling parameter at 5 levels across its range, others at mid, 600 records per history per level.
- Global: 20,000 records per continuous history with every sampling parameter (effort included) drawn from its range.
  First-order index per parameter = variance of the binned mean of the P2 indicator (10 quantile bins) divided by total
  variance.

## Tests

`unittest` for `dig()`: no-loss sanity (perfect digging of history (a) gives no gaps and first seen equal to onset
within a bin), dating error scale, detection limits (zero density gives no positives; huge density gives all positive
used layers), stratigraphic order, determinism by seed.

## Changes after seeing results

None yet. Any change will go in a dated section here and will not alter the rules above.

### Added 12 Dec 2026, after a 3 percent smoke run (changed after seeing results)

The smoke run (tiny samples, not reported) showed the linear classifier near chance at every effort. I checked it was not a
bug: feature means do differ between histories, but nuisance spread swamps them. Two analyses are **added**; no rule,
range or measure above is changed, and the verdict still uses only P2 as defined above.

1. A secondary classifier: the same L2 logistic regression on the features plus all pairwise products. Reported next to
   the primary one. The 80 percent effort statement uses the better of the two, and says which.
2. Five extreme-effort cells beyond the grid (up to 80 sites, 16 times volume, 400 layers per site, dating error down to
   1 percent), to see whether 80 percent correct calls is reachable at all and which input limits it.

### Added 12 Dec 2026, after the full run (changed after seeing results)

At extreme effort, true flickers (c) rarely showed two gaps. Inspection showed why: a few layers that straddle a true
gap carry a little use, huge volumes detect it, and dating scatter drops those positives inside the gap. One suspect
was layers built across long empty spells. I added an **optional** `hiatus_break` parameter to `dig()` (default off, so
every pre-registered number is unchanged) that forces a layer break at empty spells of 1 kyr or more, and reran the
verdict and three discrimination cells with it (`robust_p18.py`, `results/p18_robust.json`). This is a robustness check
only. The verdict rule and its inputs are unchanged.
