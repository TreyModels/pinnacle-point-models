# Festival v2 pre-registration

Written before any outcome run of the full grid. Before this file was committed, only unit tests and a handful of 4-seed smoke runs were made. The smoke runs showed that the festival exists (guests attend) at every site share tried, and that the code runs. No parameter was tuned to a result. Code: `models/festival/festival2.py` (model), `run_festival2.py` (grid), `analyze_festival2.py` (tables). `models/festival/toy.py` is unchanged.

Labels: **[M]** measured from the tide harmonics in `toy.py` (same as `models/tide_abm/tide.py`); **[A]** assumed.

## Questions

1. Mixed coast. Some bands own rich reefs (hosts); the rest have poor reefs or live inland (guests). How does the share of rich-reef width held by one site reef change who attends and what they earn?
2. Finding the date. Bands must be at the big spring tide together. A keeper holds one of three skills: (1) read the moon's shape; (2) count days across the dark moon; (3) keep a tally of moons to the big annual gathering. Does counting pay for itself through the festival? Does it persist once the festival exists, compared with a world with no festival (the P20 case, where counting died without a second job)?
3. Status and inheritance (after Borgerhoff Mulder, Bowles et al. 2009, Science). The band whose date brings most bands to the right tide gains followers. The keeper role passes to a child or to the best of K learners. The count sits in a person or in an object (a tally). How well do host status and keeper status persist across generations?

## Model summary [A unless marked]

12 bands of 25 people. Three rich reefs (hosts), nine guests. Total rich reef width 12. The site reef holds share s of it; the other two split the rest. Site shares swept: 0.34 (equal), 0.5, 0.75, 0.9.

Gathering once a year on the deepest daylight spring window (3 days) [M]. The site reef has a lower zone exposed only by the deepest springs (exposure level -0.85 m vs -0.55 m for home reefs). Food on a reef is shared among those on it, capped per person-day (toy rule). Walking costs 1 day each way at the inland return (0.25 per day). The site owner is always present and cannot refuse visitors. Willingness to go follows the toy rule: go if the last festival paid at least staying, else retry with probability 0.2. Nothing pays for meeting as such. Food in the gathering window is the only payoff. There are no learning multipliers.

Date finding. The season cue is the true date plus noise (sd 12 days). Level 1 takes the full-moon spring nearest the cue (misses dark-moon windows and the big one). Level 2 takes the nearest spring of either kind and counts days (5 counted, each off by one with probability q = 0.01). Level 3 picks the right spring unless one of 12 moons is miscounted (probability 0.01 each). A tally object divides both error rates by 4. Level 2 costs 1 day of foraging, level 3 costs 2, for a band whose keeper counts (own date, attending). Arrival within 1 day of the spring counts as present with the group. A band may follow another band's date: after each year, with probability 0.25 it copies the date source of a random attender that earned more than 0.1 food above its own. Followers do not count and pay no cost.

Skills (levels) are copied and lost. Succession at keeper death (hazard 1/25 per year): child (one apprentice) or best of K = 4 apprentices. Person-held: level 2 is learned with 0.6 and level 3 with 0.5, but with probability 0.25 the keeper dies suddenly and nothing passes. Object-held: the tally survives (loss 0.03 per succession) and passes each level with 0.85. Co-present bands lift lower levels one step with 0.3 per year. Chance contact between pairs: 0.02 per year. Innovation one step with 0.004 per band-year. Rust one step with 0.002 per year if practicing, 0.01 if not.

Status. Prestige = number of bands that follow this band's date. Host status = owning a rich reef. Each generation (25 years) each reef stays with its heir band with probability 0.8, else it goes to the guest that earned most. Host persistence is partly typed in by this inheritance rate; the food-rank correlation is the emergent version.

Years: 400 per world, first 100 dropped. Tide year offset = seed mod 19, so arms share tides by seed.

## Arms and cells

- **main**: s (4) x rule (child, best) x mode (person, object) x festival (on, off). Start level 3 (counting known). 60 seeds per cell.
- **cap1 / cap2**: festival on, s (4). Highest level any keeper can hold is 1 (moon shape only) or 2 (day count). 60 seeds.
- **emerge**: s = 0.75, start level 1, cap 3, rule x mode x festival. 60 seeds.
- **sens**: s = 0.75, one-at-a-time changes of q (0.003, 0.03), season cue sd (6, 20), walk (0.5, 2), reef inheritance (0.5, 0.95), co-presence pooling (0.1, 0.5), K (2, 8), sudden death (0, 0.5); each with cap3 child/person, cap3 best/object, and cap1. 40 seeds.

## Measures (post-burn, per world, then summarized over seeds)

- Food: mean food per band-year in the gathering window, net of walking and counting time. By host and guest.
- Pays for itself: paired difference (same seed) in food, cap3 minus cap1, and cap2 minus cap1, festival on.
- Persistence: share of bands with level >= 2 and level 3 in the last 100 years, festival on vs off (start 3), and in emerge (start 1).
- Attendance: share of bands present, by host (not counting the site owner) and guest. Right-tide share: share of attenders within 1 day of the big spring.
- Status: (a) keeper status = mean followers during a keeper's tenure (at least 5 years); intergenerational correlation between a keeper and the next keeper of the same band, pooled over seeds, for hosts and guests at tenure start. (b) Block (25-year) correlation of followers and of food between consecutive blocks, centered within world and block, pooled, split by host and guest. (c) Host-to-host persistence per generation.
- Contrasts for status: child minus best; person minus object.

## Reporting rules

Effect sizes with 95% bootstrap intervals over seeds come first. Verdicts second and labeled descriptive. Reference bars (made-up, descriptive only): food gain of 0.1 or more per band-year with an interval above 0 counts as paying; level >= 2 share above 0.5 in the last 100 years counts as persisting; a correlation difference of 0.1 or more with an interval above 0 counts as a difference between rules. Near-misses and reversals are listed. If a result depends on a typed-in assumption (host inheritance rate, rust, the 0.25 tally error factor), the results file says so. No model years are calibrated to real dates.
