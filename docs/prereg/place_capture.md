# Place-based capture, pre-run plan (19 December 2026)

Trey's *Release and Capture* and *My Computational Turn* motivate a place-based hypothesis about shellfish patches. Predictable resources might permit recurrent visits to workshops and other persistent material environments, preserving acquired knowledge between cohorts even when the mean food budget is unchanged. This first experiment isolates the material part of that mechanism. It builds on the E3c opaque-chain model, where constructed traces substantially raised the attainable complexity ceiling but ordinary decay barely mattered because knowledgeable holders quickly remade traces.

## Question and controls

Does continued occupation of one place improve the sustained, population-wide skill level relative to equal-budget bands repeatedly visiting multiple places? Are any differences explained by the locality and renewal of the physical traces?

Use E3c's same 25 people, mortality, innovation, attempts, teaching, recipe costs, fallback, and payoffs. Population, available learning time and teacher contact are fixed in all treatments. Add a campsite index with a fixed itinerary, one site or a cycle through 4 or 12 sites, with 1 or 10 model years per site. Site identity never alters payoffs, and travel has zero cost. Only access to a physical trace changes. Local traces remain at their site, decay when unattended, and can be renewed when revisited. The same stock of portable traces is a perfect mobility control. Sites initially contain no traces. This does not model shellfish ecology, camp choice, migration or development directly; residence is an exogenous mechanism test.

## Design

All simulations run 1,200 model years, paired by seeds 101–120, teaching multiplier 2, N=25, ratchet on, other E3c defaults. The main factorial varies:

- trace strength s = 0.5
- trace production probability per missing step-year = 0.05 or 0.5
- unattended trace decay per year = 0.05 or 0.25
- itinerary (sites, years stayed): (1,1), (4,1), (12,1), (12,10), (12,1) with portable traces

Additional cells: strengths 0.4 and 0.65, production 0.5 and decay 0.05, same five itineraries; s=0 fixed-place and 12-site annual control. 32 cells × 20 seeds = 640 worlds. Local and portable sites should be identical at s=0 and portable movement should reproduce the fixed-place arm exactly. Check before the production sweep. All assumptions about site visitation and physical traces are hypothetical.

Primary outcome: half-held mean level in the last 200 years (E3c `kh_late`). Secondary: trace production, net payoff in second half, and best 100-year sustained level. Report mean paired local-arm minus fixed-place difference and paired bootstrap 95% interval (seed 2302, 2,000 resamples), all cells; portable control differences should be exactly zero. Main expected direction: annual 12-site rotation reduces level relative to one site, especially when rebuilding is slow or unattended decay fast. Longer stays at the same number of places could restore the local learning environment during each stay, though the longer return period could counteract the benefit. A null or reversal is informative. No pass threshold. No choices to be made after the sweep except additional work labelled exploratory.

The comparison tests a narrow conditional mechanism: same people, same ecology and same initial skills, with a differently distributed material memory. It cannot establish that shellfish caused sedentism, that mobility was costly or that the traces existed at any particular site. Any positive result needs an empirical estimate of local traces' informational value and remaking rate; the more complete ecological model should endogenize camp movement, food predictability, transport, durable investments and developmental subsidy.
