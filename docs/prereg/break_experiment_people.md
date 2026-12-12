# Protocol: a break experiment with people (external mark against told story; filled against empty attention)

Draft protocol, 12 December 2026. It answers item 2 of section 8.3 of
`docs/brainstorm/2026-12-12-mechanism-review.md` (and item 2 of section 7 of the deep-think note). Nothing here has
been run. It needs ethics review before any data are collected.

## Why

Every lore and niche result in P17 to P21 turns on two numbers that nobody has measured:

1. **How hard the search is.** How many candidate signs a person weighs, and how long it takes to find a hidden,
   delayed sign-to-good link from nothing.
2. **How much room lore takes.** Whether holding a story you are not using makes you slower to learn something new.

P21 shows why these two numbers decide the answer (section "What P21 says this experiment must measure" below).

## Question

After a break in which nobody can use a hidden, delayed link, does a persistent external mark bring it back faster
than a told story? Does holding other, still useful knowledge (filled attention) slow the return, and does it slow a
story more than a mark?

## Task

A browser game played alone, in short sessions, in transmission chains.

- **World.** Each round is one "night" and one "day". At night the player sees a panel of signs (for example 12 small
  icons, each in one of 8 states). One sign is a cycle (like the moon: it moves through its 8 states in order every 30
  rounds and is hidden on some nights). The others change at random, and one is a near-decoy cycle of 28 rounds that
  drifts off the true one. Each day the player chooses to "go to the shore" for a chosen day L rounds ahead or to
  "stay inland". The shore pays only on days set by the true cycle (about a third of days), and some good days are
  spoiled at random (weather). Staying inland pays a small sure amount. Break-even precision is one third, as in the
  models.
- **Lead time.** L = 3 rounds in the main version (the player commits three rounds ahead). L = 1 as a check that
  persistence ("go back after a good day") works when it should.
- **Search difficulty.** Two levels: a small panel (4 signs) and a large panel (16 signs, with more states). The
  difference in discovery time between them is the first number we want.
- **Other problems (attention load).** In the filled condition the player also runs two side tasks that pay all
  through the game, each a simple sign-to-outcome link they learned in a training session (for example "when the bird
  is on the left, the fruit tree pays"). They must keep using them to earn. In the empty condition the side tasks are
  absent or trivially cued on screen.

## Chains and the break

- A chain has 5 generations of one player each.
- Generation 1 learns from nothing. Generation 2 plays with the shore open. **Generation 3 is the break**: the shore
  is closed (it never pays and the player is told the coast is out of reach), so the link cannot be used or checked.
  Generations 4 and 5 play with the shore open again.
- Between generations only what the condition allows is passed on.

## Conditions (between chains)

| Condition | What crosses the break |
|---|---|
| Nothing | nothing |
| Told story | each player may write one short message (at most 15 words) to the next; the break player receives it, may pass it on, and must keep it in mind: the message is shown once at the start and never again |
| Shuffled story | as told story, but the message the next player receives is a real message from another chain, about a different panel (same length and form) |
| External mark | marks persist in the game world: each time a player is paid at the shore after following a sign, a mark showing that sign and state is added to a shore view that any later player can open at any time. Marks fade slowly (half lost every 4 generations) |
| Decoy mark | the same number of marks, appearing at the same times, but each shows a random sign and state |

Crossed with attention: **filled** (two side tasks that keep paying) and **empty**. That is 5 x 2 = 10 cells.

Instructions are honest in every condition. Marks are described as "marks in this world, left by earlier players or
placed by the game"; we never say a decoy mark came from a player. Stories are described as messages from an earlier
player; in the shuffled condition they are "a message from an earlier player in another world". No deception beyond
what consent covers; debrief at the end.

## Measures

1. **Relighting time** (primary): rounds from the start of generation 4 until the player's choices pass an outside
   test: over a block of 30 rounds, at least 6 shore choices with precision of at least max(1/3, 1.5 x base rate).
2. **Discovery time from nothing**: the same measure in generation 1. Its spread across panel sizes is the empirical
   search difficulty that the models type in.
3. **Room taken**: in filled chains, side-task earnings in generation 3 (holding a story with no use) against
   generation 3 in nothing and mark chains. This is the cost of lore in attention, measured directly.
4. **Transfer** (secondary): at the end of generation 5 the true cycle is shifted by 7 rounds without notice. Does the
   player's plan move with it within 30 rounds? Is the decoy shift ignored?
5. What players write: code messages for whether they name the right sign and state.

## Hypotheses and pass and fail, fixed now

| Result (generation 4, main version, large panel) | Verdict |
|---|---|
| External mark relights in half the time of nothing or less, and decoy mark does not | A world store helps people. The niche result carries over from the model |
| External mark no faster than decoy mark | Marks only draw attention to the shore. No support for marks as stores |
| Told story beats shuffled story by half or more | Stories carry the pointer across a break |
| Filled attention slows told-story chains by 25% or more but does not slow mark chains | Lore takes room; marks do not. P17's crowding is real in people |
| Filled attention slows both by about the same | Attention load slows search in general; nothing special about lore |
| Generation 1 finds the link in under 60 rounds on the large panel in most chains | Search is easy for people, as P17 assumed. Pointers then have little to save |

## Size

- Unit: the chain. Outcome: log relighting time, censored at 300 rounds (Cox or censored regression).
- Assume a standard deviation of log time of about 0.8 between chains (to be checked in the pilot). To detect a halving
  (log ratio 0.69) with 80% power at 0.05 two-sided needs about 22 chains per cell. With 10 cells, 220 chains of 5
  players: 1,100 players, about 25 minutes each.
- Pilot: 10 chains per cell in two cells (nothing and external mark, filled), to estimate the spread and to check
  that the large panel is hard enough that a pointer has something to save.

## What P21 says this experiment must measure

From `results/RESULTS_p21.md`:

1. **Search difficulty decides whether any pointer matters.** When a sign-reader finds the link in 1 to 2 years (64
   candidate cues, P17's ease), no store helps: marks, stories and conventions all tie with nothing. When search takes
   a decade or more (1,024 cues or more), a pointer that names the cue cuts relighting from 6 to 30 years to about 1.
   So generation 1's discovery time on the large panel is the first number to get, and the large panel must be hard
   enough that a pointer has something to save. The pilot checks this before the main run.
2. **What a mark carries is the whole niche effect.** Marks that name the cue relit in a year; marks that say only
   "people ate here" did nothing. The experiment's mark therefore shows the sign and state, and a second version
   (place only: the shore view shows where players were paid, not what they followed) should be added if the main
   mark wins. Whether real middens could carry the cue is a separate, archaeological question.
3. **How people weigh a mark against their own trial matters.** If every search followed a mark, false marks trapped
   search and the mark arm did worse than nothing at hard search. Record, for each choice, whether the player opened
   the shore view and followed a mark, so the share of mark-following can be estimated (the model's q_point).
4. **Lore's cost depends on whether attention can be reallocated.** With fixed attention, lore survived the break and
   relit in a year despite filling almost every slot; with priced attention, lore was dropped while other problems were
   open and died out during the break. The filled condition therefore has to be a real competing demand (side tasks
   that keep paying and that the player can choose to neglect), and the measure of room taken is what the break player
   gives up on side tasks to keep the story (measure 3).
5. **Coordination needs its own test.** In P21 any shared clock, even one unrelated to tides, gave more meetings than
   the moon. This experiment does not test meeting; a two-player version (pay when both choose the same day) with a
   true and a decoy cycle would.

## Risks and limits

- A game is not a coast. The experiment measures search and memory in people now. It says nothing directly about 164 ka.
- The written message is a word channel. The model's baseline had no words. That is fine here: the question is
  whether a story in the head does better or worse than a mark in the world, not whether words were present.
- Players know they are in a game with a hidden rule. Real foragers did not know there was a rule. This makes search
  easier than in the wild and biases against pointers.
