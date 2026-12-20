# Prospective Protocol: Precise Hidalgo × Henrich × Trey Three-Way Tests (v1)

**Frozen before any simulation is implemented or executed.** Do not overwrite `three_way`, `three_way_v3`, archived residence/component results, or the December 19 preprint. All code lives in `publication/theory/hidalgo_three_way/` and all outputs live in `publication/theory/results/hidalgo_three_way_v1/`.

## Purpose

Test three exact mechanisms from César Hidalgo's 2024–2026 research (*The Infinite Alphabet*, 2025; Hidalgo & Stojkoski `arXiv:2506.18829`, 2025/2026; Hidalgo & Stojkoski `arXiv:2512.10672`, Dec 2025; *Knowledge is Non-Fungible*, 2024) directly against demographic scale (**Henrich world**, population size $N$) and extended juvenility (**Trey world**, subsidized juvenile practice window $\tau$) within the shared ordered-guessing, finite-budget acquisition framework (`V=5, A=12, m=2, cap=3`, `c_step=0.1, f=1`).

## Common Life-History & Statistical Conventions

- Two-stage survival matching `three_way_v3`: juvenile survival $q_j = \exp(-1/90)$; adult survival $q_a$ calibrated for each $\tau$ so expected learning-before-death periods stay constant at $L = 45.50185$ (`design.calibrated_adult_survival`).
- 5-year post-abandonment retry cooldown (fresh episode on retry) across all experimental arms.
- Horizon: 1,000 years; late-period metrics averaged over the final 500 years (`y >= 500`).
- 50 independent worlds per cell; 5,000-replicate seed-paired percentile bootstrap intervals over whole worlds.
- Python 3.9 compatible (`numba.njit` accelerated), deterministic replay verified via SHA-256 checksums on raw world CSVs.

---

## Test 1: Hidalgo Capability Traps & Unconditional-vs-Conditional Convergence (`arXiv:2512.10672`)

- **Seeds:** `201001–201050` (fresh, disjoint from all prior experiments).
- **Matched 6-step target graph family (`b*` = 2, 3, 4, 5):**
  - Every graph has the same 6-step target (`target_prod`, 5 component operations + 1 assembly step = 6 nominal steps, `pay=20`, `budget=100`, zero standalone component reward).
  - Auxiliary stepping-stone products (`pay=20`, `budget=100`) create exact minimum-bottleneck barriers $b^* \in \{2, 3, 4, 5\}$ verified by the exact graph solver (`components/model.py`):
    - `b*=2`: components $c_0(1), c_1(1), c_2(1), c_3(1), c_4(1)$; auxiliaries `a1:[c0]` (2 steps), `a2:[c0,c1]` (2 new), `a3:[c0,c1,c2]` (2 new), `a4:[c0,c1,c2,c3]` (2 new), `a5:[c0,c1,c2,c3,c4]` (2 new) → `target:[c0..c4]` (1 assembly step; max jump = 2).
    - `b*=3`: components $c_0(2), c_1(1), c_2(1), c_3(1)$; auxiliaries `a1:[c0]` (3 steps), `a2:[c0,c1,c2]` (3 new), `a3:[c0,c1,c2,c3]` (2 new) → `target:[c0..c3]` (assembly=1; total 6, max jump = 3).
    - `b*=4`: components $c_0(3), c_1(1), c_2(1)$; auxiliary `a1:[c0]` (4 steps), `a2:[c0,c1,c2]` (3 new) → `target:[c0,c1,c2]` (assembly=1; total 6, max jump = 4).
    - `b*=5`: components $c_0(4), c_1(1)$; auxiliary `a1:[c0]` (5 steps) → `target:[c0,c1]` (assembly=1; total 6, max jump = 5).
    - *(Exact $b^*$ for every graph is asserted in unit tests using an exhaustive shortest-max-jump graph solver before any production run.)*
- **Grid:** `b_star` $\in \{2, 3, 4, 5\}$ × `init_state` $\in \{\text{empty}, \text{endowed}\}$ × `N` $\in \{25, 50, 100, 200\}$ × `arm` $\in \{(\tau=0, \text{free}), (\tau=10, \text{free}), (\tau=10, \text{moderate})\}$ = 96 cells × 50 worlds = **4,800 worlds**.
- **Outcomes:** `late` target prevalence, `persist` (never zero in endowed / late >= 0.5), `converged` (late >= 0.5 from empty), `first_target` year, **hysteresis gap** = `late(endowed) - late(empty)`.

---

## Test 2: Endogenous Surplus Reinvestment (Riccati Feedback $\gamma$ × Juvenility $\tau$, `arXiv:2512.10672`)

- **Seeds:** `202001–202050`.
- **Mechanism:** Replace exogenous youth-slot caps with **output-funded provisioning**:
  - Each adult $i$ generates annual surplus $S_i = \sum_{j \in \text{prod}} \mathbf{1}[i \text{ holds } j] \cdot y_j$, where auxiliary products yield $y_j = 20$ and the complex target yields $y_{\text{target}} = 20 \cdot \text{bonus}$ (`bonus` $\in \{1, 3\}$).
  - Total band surplus $S_{\text{band}} = \sum_i S_i$ funds up to $\lfloor S_{\text{band}} / c_{\text{youth}} \rfloor$ supported youths per year (when $c_{\text{youth}} > 0$; free upper bound when $c_{\text{youth}} = 0$). Teaching slots remain capped at `cap=3` per skilled adult.
  - Youths receive 12 subsidized raw attempts/year only when funded by band surplus (allocated in shuffled order; unsupported youths still get baseline 12 attempts).
- **Grid:** `scaffold` $\in \{\text{disjoint } (b^*=5), \text{mid } (b^*=4), \text{shared } (b^*=3)\}$ × `init_state` $\in \{\text{empty}, \text{endowed}\}$ × `N` $\in \{25, 100\}$ × `bonus` $\in \{1, 3\}$ × `regime` $\in \{(\tau=0, c=0), (\tau=10, c=0), (\tau=10, c=10), (\tau=10, c=30), (\tau=10, c=60)\}$ = 120 cells × 50 worlds = **6,000 worlds**.
- **Outcomes:** `late` target prevalence, `persist`, `support_rate` (fraction of juvenile-years funded by endogenous surplus), `mean_surplus_per_adult`, `late_aux_products` (mean auxiliary products held per adult).

---

## Test 3: Hidalgo Personbytes (Specialist Division of Labor) vs. Single-Head Mastery

- **Seeds:** `203001–203050`.
- **Mechanism:** A complex technology requires $M \in \{4, 6\}$ distinct independent modules, each of difficulty $k_{\text{mod}} \in \{3, 4\}$ opaque steps ($V=5$, search space $5^{k_{\text{mod}}}$ per module, per-module `pay=20`, `budget=100`, `cost = 0.2 * k_mod`).
  - **Generalist (Single-Head):** Every learner attempts all $M$ modules sequentially (choosing lowest-rank unmastered module); a year counts as **collectively capable** if at least one individual holds all $M$ modules simultaneously.
  - **Specialist Random (Personbyte, uncoordinated):** On birth (or start), each individual is assigned 1 module uniformly at random (can only learn that module). The band is **collectively capable** in year $y$ if and only if *every* module $1 \dots M$ has at least one living skilled specialist ($\prod_{m=1}^M \mathbf{1}[\text{holders}_m \ge 1] = 1$, exact weak-link O-ring production!).
  - **Specialist Needed (Personbyte, scarcity-guided):** On birth, each individual chooses the module with the fewest current living specialists (ties broken randomly). Same exact weak-link collective capability rule.
  - Initial state: endowed (initial adults distributed evenly across modules in specialist arms; all adults hold all $M$ modules in generalist arm).
- **Grid:** `N` $\in \{10, 25, 50, 100, 200\}$ × `architecture` $\in \{\text{generalist}, \text{specialist\_random}, \text{specialist\_needed}\}$ × `M` $\in \{4, 6\}$ × `k_mod` $\in \{3, 4\}$ × `arm` $\in \{(\tau=0, \text{free}), (\tau=10, \text{free}), (\tau=10, \text{moderate})\}$ = 180 cells × 50 worlds = **9,000 worlds**.
- **Outcomes:** `collective_late` (fraction of final 500 years in which all $M$ modules are jointly present in the band — or held by $\ge 1$ generalist in generalist arm), `collective_persist` (never loses collective capability AND `collective_late >= 0.5`), `mean_modules_covered` (average fraction of the $M$ modules alive in late half), `mean_min_holders` (average count of the scarcest module's holders in late half).

---

## Verification Gate

Each test must include unit tests checking:
1. Exact graph bottleneck $b^*$ via exhaustive solver (Test 1 & Test 2).
2. Exact surplus conservation and zero-surplus $\implies$ zero-support behavior (Test 2).
3. Exact weak-link O-ring collective capability (missing 1 of $M$ modules $\implies$ 0 collective output) and specialist 1-module cap (Test 3).
4. Deterministic replay (running a verification subset twice gives identical outputs) and `SHA256SUMS` for all raw world CSVs.
