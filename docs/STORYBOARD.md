# Storyboard for the public page (Atlas Worlds / GitHub Pages)

One scrolling page, fixed best settings, no sliders. Each scene: one chart or animation, one sentence of takeaway.
Wrong turns stay in, marked plainly. Honesty notes are part of the design, not footnotes.

## Opening: the puzzle
Modern behaviour appears and vanishes many times before it sticks (Middle Stone Age "flicker": d'Errico & Stringer 2011;
Powell, Shennan & Thomas 2009). Timeline 300-40 ka: Pinnacle Point shellfish and ochre (~164 ka, Marean et al. 2007),
Blombos engravings, Still Bay, Howiesons Poort. Static, from published dates.
Two questions: what paid for it, and how was the knowledge kept?

## Hypothesis A: the coastal windfall
1. The coast keeps a calendar. Animation: one month of Mossel Bay tide (models/provisioning/prov.py `tides()`), daylight
   shaded, shellfish bed lit when exposed (~10 good days/month around full and new moon).
2. Shellfish alone are not enough. Bar chart: band size, inland-only vs shore without calendar vs shore with calendar,
   at 1.5x and 3x (results/RESULTS_p14.md). Note: 1.5x is the measured average (De Vynck et al. 2016), 3x the best case.
3. Wrong turn shown: the early free 60% windfall (baked in).
4. Nets make it work. Line/bar: band size and skill vs net catch 1.0/1.25/1.5/2.0x (results/RESULTS_p5.md).
   On screen: rope and stones do not fossilise. Honest line: the only measured cast-net rate (modern gear, lake) is ~1x,
   where nets do nothing.

## Hypothesis B: Henrich or Hidalgo? Both
5. Henrich: nets raise skill via headcount while knowledge per person falls slightly (RESULTS_p5.md columns pop_coast,
   skills_pp_coast).
6. Hidalgo: the calendar as four pieces with prerequisites; few hold all four (prophet model, full_holders).

## Layers we had to add
7. Prophet. Centrepiece animation: 10 bands as dots over 2,000 years; glow = forecaster, halo = lore spreading/fading.
   NEEDS a year-by-year run log (current results are summaries): add per-year, per-band output to models/prophet/prophet.py
   (leader holds all four pieces, lore level) and export JSON for the animation.
8. Lore: rediscovery with and without lore (RESULTS_p8.md: origins, prophet_share).
9. Office or trap: phase diagram from results/p10_mc.json, x = teaching fidelity f0, y = deference delta, colour = regime
   (no forecasting / lone prophet / lasting office / entrenched), definitions in models/prophet/mc_prophet.py.
10. Master variable: bar chart of Spearman correlations from RESULTS_p10.md.
11. "Wait, why aren't adults learning?" Before/after: forecasting vs window length without ZPD (RESULTS_p11.md) and with
    ZPD (RESULTS_p12.md); band size vs window (the cost of delayed childbearing).
12. Where did they live? Shore weeks vs inland camping cost q, spring vs neap (RESULTS_p13.md).
13. Shocks: band die-outs and forecaster survival under inland shocks (RESULTS_p15.md).

## Closing
Chain diagram: coast -> calendar -> prophet -> office -> teaching -> adolescence -> cooperative nest (predicted) -> bow ->
out of Africa (not run). Receipts table: measured vs assumed vs failed, linking to files in this repo.

## Interpretation notes (author's, present as interpretation, not model output)
- Knowledge like the tide cycle would be encoded in something like songlines: spiritual, animist. Whoever works out the
  cycle is seen as a prophet. The model represents the role, not the content.
- Lore links to the "planning" leap in the author's Hominids paper: knowing that the problem is solvable.
- Ochre/body marking as marks of earned competence is a hypothesis the model makes concrete, not something it shows.
