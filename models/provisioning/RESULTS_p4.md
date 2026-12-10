# rev P4: fishing x calendar (fish.py, fish_results.json)
Fishing = learned skill, band proficiency ~Beta(6,4) per year; adds F x skill x depth food-hours per exposed hour,
depth = how far below the bed threshold the water drops (/0.15 m, cap 2), so spring lows pay most. F in inland-hour units [H].
12 years, 3 training, 2 seeds; figures are extra food as share of a day.

Published ratio 1.5, perfect calendar minus live watching:
  shore: ~0 at every F (watching is enough)
  30 min: +0.1% (no fish) -> +1.0% / +1.1% / +1.4% (F=1/2/4)
  1 h:    0 (no fish)     -> +0.6% / +2.1% / +5.2%
At 1 h, fishing without a calendar is worth ~0 (live 0.0-0.3%); with a perfect calendar 0.6-5.5%. Super-additive.
Learned lunar-day table minus live: <= +0.2% at 1 h, negative near camp, at every F. Generous variants (3 h stay,
arrive 1.5-2 h early) at most +3.0% vs perfect +7.4% (ratio 3, F=2), and ~0 at ratio 1.5.
Verdict: complementarity confirmed for a perfect forecast; the learnable calendar still captures little. Bottleneck = prediction, not payoff.

## P4b: nets / tidal traps (trap.py, trap_results.json)
Gear, not skill: catch = C x depth, available only within 30 min of the day's lowest daylight water (stranded fish), C in inland-hours per hour.
Ratio 1.5, 1 h walk, learned table minus live: C=2 0, C=4 +2.0%, C=8 +1.5%. First positive learnable-calendar result. Perfect minus live +2.5/+6.6/+7.1%.
Ratio 3, 1 h: learned +0.2/+0.8/+1.8%. At the shore the calendar is useless (learned loses 2-6% because it skips days a watcher would use).
2 seeds only; catch size is a guess. Evidence: Cape stone traps work on spring lows, age uncertain (maybe ~5,000 BP or younger; Hine et al. 2010).

## P4c: beach cast nets (castnet.py, castnet_results.json)
Netting at any tide in calm daylight, N inland-hours/hour, up to 6 h a day. Calendar = perfect leave time vs go at dawn on calm days.
Calendar adds <=0.5% of daily food whenever N>=1 (vs 1.8-4.6% with shellfish alone, against this naive rule). Nets pay only if N>1:
at the shore, ratio 1.5, N=1.5 +20% food, N=2 +40%; 1 h walk N=1.5 +7%, N=2 +27%. Nets substitute for the calendar; they don't complement it.

## Evidence check (2026-12-09)
- CORRECTION to P4b: Hine 2010 / Hine & Sealy concluded a pre-colonial age for Cape stone fish traps "can no longer be entertained"; traps documented built by historic communities (19th-20th c.).
- Oldest direct cordage: Abri du Maras, 3-ply inner-bark cord, 41-52 ka, Neanderthal (Hardy et al. 2020 Sci Rep).
- Net sinkers: Maedun Cave, Korea ~29 ka (claimed, doubted); earliest preserved nets Mesolithic (e.g. Antrea). Gönnersdorf engravings ~15.8 ka may depict nets.
- South Africa: MSA marine fish rare (only Blombos, Klasies high counts; Van Niekerk 2011). LSA bone "gorges" on Western Cape imply plant-fibre lines (Bradfield 2019). Nothing near 164 ka for nets.
- Cast-net yield calibration: modern nylon cast net, Lake Kerinci, 1.74 kg/h. At ~60% edible and ~1,000-1,200 kcal/kg edible, ~1,000-1,250 kcal/h, i.e. N ~1.0-1.25 x inland plants -> the regime where nets add ~nothing. A fibre net on a surf beach is probably lower.
