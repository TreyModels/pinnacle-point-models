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


def solo_payoff(X, Y, ages, R, learn_age, k0):
    """Mean payoff per productive person-year for solo learners at events k0..E-1.
    X, Y: (reps, E). A person aged a at event k has lived through the m = floor((a-learn_age)/R) events before k."""
    reps, E = X.shape
    c1 = np.concatenate([np.zeros((reps, 1)), np.cumsum(Y, 1)], 1)
    c0 = np.concatenate([np.zeros((reps, 1)), np.cumsum(1 - Y, 1)], 1)
    cx1 = np.concatenate([np.zeros((reps, 1)), np.cumsum(X * Y, 1)], 1)
    cx0 = np.concatenate([np.zeros((reps, 1)), np.cumsum(X * (1 - Y), 1)], 1)
    m_all = np.floor((np.asarray(ages) - learn_age) / R).clip(0).astype(np.int64)   # (K,)
    tot = np.zeros(reps)
    n = 0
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
        tot += pay(act, Y[:, a:b, None]).sum((1, 2))
        n += (b - a) * len(ages)
    return tot / n


def ledger_payoff(X, Y, R, fs, rng, k0):
    """Institution ledger payoff, mean per event, for each fidelity in fs. Returns (reps, len(fs))."""
    reps, E = X.shape
    fs = np.asarray(fs, float)
    nf = len(fs)
    d = fs ** (R / GEN)                                       # weight kept per event step
    dsd = (1.0 - fs) * SIGMA_U * sqrt(R / GEN)                # drift sd per event step
    n1 = np.zeros((reps, nf)); n0 = np.zeros((reps, nf))
    m1 = np.zeros((reps, nf)); m0 = np.zeros((reps, nf))
    tot = np.zeros((reps, nf))
    for k in range(E):
        x = X[:, k, None]; y = Y[:, k, None]
        if k >= k0:
            act = decide(x, n1, n0, n1 * m1, n0 * m0)
            tot += pay(act, y)
        n1 *= d; n0 *= d
        m1 += dsd * rng.standard_normal((reps, nf))
        m0 += dsd * rng.standard_normal((reps, nf))
        yy = y.astype(bool)
        n1 = n1 + yy; n0 = n0 + ~yy
        w1 = np.where(yy, 1.0 / np.maximum(n1, 1e-9), 0.0)
        w0 = np.where(~yy, 1.0 / np.maximum(n0, 1e-9), 0.0)
        m1 = m1 + w1 * (x - m1)
        m0 = m0 + w0 * (x - m0)
    return tot / (E - k0)


def horizon(R, T_min=900.0, n_cycles=36):
    T = max(T_min, n_cycles * R)
    E = int(round(T / R))
    return E, int(0.6 * E)


def run_cell(R, S, tau, learn_age, reps, seed, fs, cell_id=0, T_min=900.0):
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
    out['solo'] = solo_payoff(X, Y, ages, R, learn_age, k0)
    ages35 = np.array([33.0, 34.0, 35.0, 36.0, 37.0])
    out['solo35'] = solo_payoff(X, Y, ages35, R, learn_age, k0)
    out['inst'] = ledger_payoff(X, Y, R, fs, np.random.default_rng([seed, cell_id, 2]), k0)
    return out
