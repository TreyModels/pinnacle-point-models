"""P22: when does an institution beat persistence and solo trial-and-error? (return cycle R, cue signal-to-noise S)

One recurring event with return period R years. Before each event the world shows a cue X. The event is "on"
(Y = 1) with base rate B. Y follows a two-state chain across events: it repeats the last event with probability
phi = exp(-R / tau) and is redrawn (Bernoulli B) otherwise. The cue is Normal(S * (Y - 0.5), 1), so S is d-prime.
Acting pays +g if Y = 1 and costs C_WRONG * g if Y = 0. Nothing is typed in: payoff is earned from simulated events.
g = R / B, so a forecaster who knew every event in advance earns exactly 1 per year (V = 1) at every R.

Arms (all see the same events and cues; no arm gets a learning multiplier):
  null        never act (payoff 0)
  persist     act if the last event was on ("do what last worked")
  solo        each person is a Bayesian plug-in learner using only the events they lived through since age LEARN_AGE
  oracle      knows the cue rule exactly (an upper bound, not an arm)
  inst        a ledger of every past event, held in an institution. It loses a share of its weight per generation
              (fidelity f is the share kept per 25-year generation) and its class means drift as a random walk with
              variance (1-f)^2 per generation. Everyone acts on the ledger. It costs KAPPA per person-year, paid
              whether the event comes or not (analysis subtracts it).
"""
import numpy as np
from math import exp, log, sqrt

B = 0.30            # base rate of the event being on
C_WRONG = 0.5       # cost of acting wrongly, relative to the gain from acting rightly
GEN = 25.0          # years per generation (transmission step)
PROD0, PROD1 = 15.0, 60.0
LOG_C = log(C_WRONG)
PRIOR_B_W = 2.0     # prior weight (events) on the base rate B
SIGMA_U = 1.0       # drift scale (cue units)
K_AGES = 12
# survival layer (amendment 1): same decisions, scored as a band's log food stock
R0_GROWTH = 0.02       # surplus growth of the stock per year
FLOOR, CAP = -1.5, 1.0 # starvation floor and storage cap on ln(stock); start at 0
SURV_YEARS = 1000.0
ELL_ANN = (0.10, 0.03, 0.10)   # annual stake (ln units) by variant: main, mild, capped
ELL_CAP = (np.inf, np.inf, 1.0)  # per-event loss cap by variant
KAPPAS = (0.025, 0.05, 0.10)


def phi_stay(R, tau):
    return exp(-R / tau)


def make_events(rng, reps, E, R, tau):
    """Y (reps, E) from the persistence chain; eps (reps, E) standard-normal cue noise."""
    stay = rng.random((reps, E)) < phi_stay(R, tau)
    stay[:, 0] = False
    redraw = (rng.random((reps, E)) < B).astype(np.int8)
    idx = np.where(stay, 0, np.arange(E)[None, :])
    idx = np.maximum.accumulate(idx, axis=1)
    Y = np.take_along_axis(redraw, idx, axis=1)
    eps = rng.standard_normal((reps, E))
    return Y, eps


def decide(x, n1, n0, sx1, sx0):
    """Act if the plug-in posterior odds of Y = 1 exceed C_WRONG. n*, sx* are class counts and sums of x."""
    bh = (PRIOR_B_W * B + n1) / (PRIOR_B_W + n1 + n0)
    mu1 = sx1 / (n1 + 1.0)
    mu0 = sx0 / (n0 + 1.0)
    lo = np.log(bh / (1.0 - bh)) + ((x - mu0) ** 2 - (x - mu1) ** 2) / 2.0
    return lo > LOG_C


def pay(act, Y):
    """Net payoff per event in units of V (a perfect forecaster earns 1 per year)."""
    return act * (Y - C_WRONG * (1 - Y)) / B


def oracle_decision(x, S):
    lo = log(B / (1 - B)) + ((x + S / 2) ** 2 - (x - S / 2) ** 2) / 2.0
    return lo > LOG_C


def solo_actfrac(X, Y, ages, R, learn_age, k0):
    """Share of people (spread evenly over `ages`) who act, at each event k0..E-1. Shape (reps, E-k0).
    A person aged a at event k has lived through the m = floor((a-learn_age)/R) events before k."""
    reps, E = X.shape
    c1 = np.concatenate([np.zeros((reps, 1)), np.cumsum(Y, 1)], 1)
    c0 = np.concatenate([np.zeros((reps, 1)), np.cumsum(1 - Y, 1)], 1)
    cx1 = np.concatenate([np.zeros((reps, 1)), np.cumsum(X * Y, 1)], 1)
    cx0 = np.concatenate([np.zeros((reps, 1)), np.cumsum(X * (1 - Y), 1)], 1)
    m_all = np.floor((np.asarray(ages) - learn_age) / R).clip(0).astype(np.int64)   # (K,)
    out = np.zeros((reps, E - k0))
    step = max(1, 2_000_000 // (reps * len(ages)))
    for a in range(k0, E, step):
        b = min(E, a + step)
        k = np.arange(a, b)
        lo = np.clip(k[:, None] - m_all[None, :], 0, None)            # (ke, K)
        hi = np.broadcast_to(k[:, None], lo.shape)
        def win(c):
            return c[:, hi] - c[:, lo]                              # (reps, ke, K)
        n1, n0, sx1, sx0 = win(c1), win(c0), win(cx1), win(cx0)
        act = decide(X[:, a:b, None], n1, n0, sx1, sx0)
        out[:, a - k0:b - k0] = act.mean(2)
    return out


def solo_payoff(X, Y, ages, R, learn_age, k0):
    """Mean payoff per productive person-year for solo learners at events k0..E-1."""
    frac = solo_actfrac(X, Y, ages, R, learn_age, k0)
    return pay(frac, Y[:, k0:]).mean(1)


def ledger_run(X, Y, R, fs, rng, k0, fixed_frac, kappas=KAPPAS, survival=True):
    """Institution ledger payoff per event for each fidelity (reps, nf), and the survival layer for all arms.
    fixed_frac: dict name -> (reps, E_w) act share for null/persist/oracle/solo over the last E_w events.
    Survival arms: null, persist, oracle, solo, then inst for each (kappa, f). Returns (payoff, alive, growth, names)."""
    reps, E = X.shape
    fs = np.asarray(fs, float)
    nf = len(fs)
    Ew = min(E, int(np.ceil(SURV_YEARS / R)))
    kw = E - Ew
    d = fs ** (R / GEN)
    dsd = (1.0 - fs) * SIGMA_U * sqrt(R / GEN)
    n1 = np.zeros((reps, nf)); n0 = np.zeros((reps, nf))
    m1 = np.zeros((reps, nf)); m0 = np.zeros((reps, nf))
    tot = np.zeros((reps, nf))
    nk = len(kappas)
    base = ['null', 'persist', 'oracle', 'solo']
    na = 4 + nk * nf
    kap_vec = np.concatenate([np.zeros(4), np.repeat(np.asarray(kappas), nf)])   # cost kappa of each survival arm
    nv = len(ELL_ANN)
    ell_ann = np.asarray(ELL_ANN)[:, None, None]
    lw = np.zeros((nv, reps, na)); alive = np.ones((nv, reps, na), bool); grow = np.zeros((nv, reps, na))
    fixed = np.stack([fixed_frac[n] for n in base], 2)                           # (reps, Ew, 4)
    for k in range(E):
        x = X[:, k, None]; y = Y[:, k, None]
        act = None
        if k >= k0 or (survival and k >= kw):
            act = decide(x, n1, n0, n1 * m1, n0 * m0)
        if k >= k0:
            tot += pay(act, y)
        if survival and k >= kw:
            a_all = np.concatenate([fixed[:, k - kw, :], np.tile(act.astype(float), (1, nk))], 1)   # (reps, na)
            ell = np.minimum(ell_ann * R / B, np.asarray(ELL_CAP)[:, None, None])               # (nv,1,1)
            yb = y[None]                                                                       # (1,reps,1)
            dl = -ell * (1 - a_all[None]) * yb - C_WRONG * ell * a_all[None] * (1 - yb) \
                 + R0_GROWTH * R - kap_vec[None, None, :] * ELL_ANN[0] * R
            grow += dl
            lw = np.minimum(lw + dl, CAP)
            alive &= lw > FLOOR
        n1 *= d; n0 *= d
        m1 += dsd * rng.standard_normal((reps, nf))
        m0 += dsd * rng.standard_normal((reps, nf))
        yy = y.astype(bool)
        n1 = n1 + yy; n0 = n0 + ~yy
        w1 = np.where(yy, 1.0 / np.maximum(n1, 1e-9), 0.0)
        w0 = np.where(~yy, 1.0 / np.maximum(n0, 1e-9), 0.0)
        m1 = m1 + w1 * (x - m1)
        m0 = m0 + w0 * (x - m0)
    names = base + [f'inst_k{kp}_f{f}' for kp in kappas for f in fs]
    return tot / (E - k0), alive, grow / (Ew * R), names


def horizon(R, T_min=1400.0, n_cycles=36):
    T = max(T_min, n_cycles * R)
    E = int(round(T / R))
    return E, int(0.6 * E)


def run_cell(R, S, tau, learn_age, reps, seed, fs, cell_id=0, T_min=1400.0, survival=True):
    """All arms on common events. Returns per-rep mean payoffs (units of V per person-year, before institution cost)."""
    E, k0 = horizon(R, T_min)
    rng = np.random.default_rng([seed, cell_id])
    Y, eps = make_events(np.random.default_rng([seed, cell_id, 1]), reps, E, R, tau)
    X = S * (Y - 0.5) + eps
    ev = slice(k0, E)
    out = {}
    out['null'] = np.zeros(reps)
    prev = np.concatenate([np.zeros((reps, 1), dtype=Y.dtype), Y[:, :-1]], 1)
    out['persist'] = pay(prev, Y)[:, ev].mean(1)
    out['oracle'] = pay(oracle_decision(X, S), Y)[:, ev].mean(1)
    ages = PROD0 + (PROD1 - PROD0) * (np.arange(K_AGES) + 0.5) / K_AGES
    ages35 = np.array([33.0, 34.0, 35.0, 36.0, 37.0])
    out['solo35'] = solo_payoff(X, Y, ages35, R, learn_age, k0)
    Ew = min(E, int(np.ceil(SURV_YEARS / R)))
    kw = E - Ew
    frac = solo_actfrac(X, Y, ages, R, learn_age, min(k0, kw))
    off = min(k0, kw)
    out['solo'] = pay(frac[:, k0 - off:], Y[:, k0:]).mean(1)
    fixed = {'null': np.zeros((reps, Ew)), 'persist': prev[:, kw:].astype(float),
             'oracle': oracle_decision(X[:, kw:], S).astype(float), 'solo': frac[:, kw - off:]}
    pinst, alive, grow, names = ledger_run(X, Y, R, fs, np.random.default_rng([seed, cell_id, 2]), k0, fixed, survival=survival)
    out['inst'] = pinst
    if survival:
        out['surv_names'] = names
        out['alive'] = alive
        out['growth'] = grow
    return out
