# Protocol: a break experiment with people

Draft protocol for item 2 of section 8.3 in `docs/brainstorm/2026-12-12-mechanism-review.md` (deep-think note, section 7, item 2). Written 12 December 2026, after P21. Not yet run. Nothing here has been seen by an ethics board.

## Why

The P17 to P21 models turn on two numbers that were typed in:

1. **How hard the search is.** How long it takes a group with no help to find a hidden, delayed link between a visible sign and a reward.
2. **How much room lore takes.** How much a held story, unrelated to the task, slows that search.

P21 showed that every verdict moves with these two numbers (see "What P21 says about the design" below). This experiment measures them in people, and it tests the one claim the niche view makes that the lore view does not: knowledge left in the world helps the next group without filling their heads.

## Question

After all the knowers leave, does a new group find a hidden delayed link faster when it inherits (a) an external trace or (b) a told story, and does a full head (an unrelated memory load) slow them, and slow the story more than the trace?

## Design

2 x 3 between groups, plus a check arm.

| Factor | Levels |
|---|---|
| Inheritance | **none**; **story** (one spoken sentence from the last generation naming the sign); **trace** (marks the last generation left on the board, kept on screen, no words); **decoy trace** (the same number of marks, placed at random; check arm) |
| Attention | **empty**; **full** (hold 4 unrelated sign-reward pairs from a second, paid side task through the whole session) |

Main cells: inheritance {none, story, trace} x attention {empty, full}. Decoy trace is run with empty attention only, as the null for the trace arm (as in P21).

### The task (a lab shore)

- A screen shows a row of "nights". Each night several streams are visible: a slow cycle with 8 shapes (the "moon"), a drifting decoy cycle, and k noise streams, all as simple icons.
- Each night the player decides whether to go to the "shore" L nights later or stay. Shore pays +2 points if the shore is open and -1 if closed; staying pays 0. The shore opens on the days the moon cycle predicts, with weather noise (open on about 0.5 of the right days and 0.08 of the wrong ones, matching P21's tide).
- The player learns whether the shore was open only on nights they went (P21's rule: yesterday is known only to those who went).
- Search difficulty is set by k (noise streams) and L (lead time). See below for values.

### Generations and the break

- Chains of 4 groups of 3 players. Generation 1 starts with no help and plays until all three earn on at least 70% of shore trips over 20 trips, or 40 minutes.
- **The break.** All of generation 1 leaves. Generation 2 never meets them. What passes depends on the arm: nothing; one sentence written by generation 1 ("story"); the marks generation 1 placed on the shared board ("trace"); or random marks of the same number ("decoy").
- Then the rule changes for a final block (**transfer**): the moon offset moves by a quarter cycle. This separates a group that learned "the moon matters" from one that copied a pair.

### Marks (trace arms)

Any player may place a mark on the board after a paid shore trip. A mark stays and shows the stream icons of the night that sent them (the same content as P21's generous trace). Marks cost nothing to keep and need not be remembered.

### Full attention

A side task runs throughout: four pairs (shape -> colour) shown at the start, probed at random times, paid per correct answer. It is unrelated to the shore. This is P17's "true lore about rain and fish". Players may drop the side task at any time and lose its pay, so the slot is **priced**, as P21's rules require.

## Measures

1. **Rediscovery time**: trips until a group reaches 70% paid trips over 20 (primary).
2. **Search cost**: wrong pairs tried before the right one, read from choices.
3. **Room taken**: the difference in rediscovery time between full and empty attention, within each inheritance arm.
4. **Transfer**: trips to criterion after the offset moves.
5. **Who drops the side task**, and when (priced crowding).

## Predictions written before running

| Pattern | Reading |
|---|---|
| Trace faster than none by half or more, decoy not faster | Niche helps. Matches the P21 niche rule |
| Trace no faster than decoy | Stimulus enhancement only |
| Story slowed by full attention more than trace is (interaction, story x full > trace x full) | Lore costs room; traces do not. The P17 crowding is real in people |
| No interaction | The model's crowding cost is not seen in people |
| Story beats trace under full attention with a priced side task | The reverse check: P17's crowding was an artefact; the lore ratchet is back |
| Story or trace speeds rediscovery but not transfer | They pass a pair, not the idea "the moon matters" |
| None faster than about 3 to 5 minutes from scratch | Search is easy in people too; the models' easy-search setting is the realistic one |

## Size

Pilot first: 6 chains (2 per inheritance arm, empty attention) to time the search from scratch at three difficulties. Then the main study. With rediscovery times spread like P21's (a coefficient of variation near 0.8), detecting a halving at 80% power with alpha 0.05 needs about 20 chains per cell (log-time t-test). Six main cells plus the decoy arm: about 140 chains, 1,700 players over four generations. Online is realistic; a lab study would need a smaller grid (drop full attention from the story arm, keep the interaction test in trace and none).

## Analysis

Pre-register before the main study. Primary: a survival model of trips to criterion (censored at 40 minutes) with inheritance, attention and their interaction, chain as a random effect. Report medians with bootstrap 95% intervals, as in P21. Secondary: transfer, side-task dropping.

## Ethics and practice

Adults only, informed consent, pay at or above the local minimum for the expected time, no deception beyond not telling players the rule. No personal data beyond age band and payment details held by the platform.

## What P21 says about the design

(Filled in from `results/RESULTS_p21.md`.)

1. **Search difficulty decides everything.** When the sign was found from scratch in 1 to 6 model years (P17's setting, no noise streams), base was within 25% of every arm and traces could not halve relighting. With 8 or 32 irrelevant streams (search of 8 to 58 years), a trace cut relighting to 2 to 3 years and a random trace did nothing. So the pilot's first job is to place people on this scale: time from scratch to criterion at k = 2, 6 and 12 noise streams. Choose the main study's k so that the "none" arm takes at least five times as long as one generation needs to read a mark. If people find the link in minutes at every k, report that and stop: the easy-search world is then the realistic one.
2. **Lore load is the second number.** Fixed-slot lore slowed relighting 2.4 to 12 times at easy and moderate search, and pricing slots halved that cost but never removed it. The side task therefore has to be paid enough that holding it is worth something, and players must be free to drop it. Record when they drop it: P21 predicts dropping only when the shore problem returns and pays.
3. **Traces that point to the wrong pair are the null.** In P21 a decoy trace was as slow as nothing. Keep the decoy arm even if the budget is tight.
4. **The generous trace is the open question.** P21's trace showed the night's moon shape. The experiment copies that on purpose (an upper bound). A second study should give marks that show only that someone was paid ("a midden"), with no stream icons.
5. **Do not measure coordination here.** A shared convention added almost no meeting in P21. It is not worth a cell.
6. **Lead time mattered little** in P21. Fix L at 3 nights.
