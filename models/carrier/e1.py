"""E1 carrier wave: bundle a frequent lunar practice with a rare-event ledger (reuses P22 model code).

The rare rule is the P22 institution ledger (fidelity f per 25-year generation, cost kappa = 0.05 V).
The bundle adds a lunar practice rehearsed N_REH = 26 times a year (about every 2 weeks). It earns no food.
Each rehearsal also rehearses the whole package. Rehearsal-to-fidelity link L (per rehearsal): the yearly copying
drift is divided by m = 1 + L * N_REH. Drift per generation is (1 - f); so effective fidelity is
f_eff = 1 - (1 - f) / (1 + L * N_REH). L = 0 is the P22 unbundled institution (no rehearsal benefit).
Overhead cost: extra kappa_o per person-year (units of V), paid whether or not the event comes.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'returncycle'))
import numpy as np
import p22

N_REH = 26.0
LS = (0.0, 0.003, 0.01, 0.03, 0.1, 0.3, 1.0)
FB = (0.8, 0.9)                       # base fidelity of the rare rule (main 0.9)
OVER = (0.0, 0.025, 0.05, 0.10, 0.20)  # overhead of the lunar practice, on top of kappa = 0.05
KAPPA0 = 0.05
KAPS = tuple(round(KAPPA0 + o, 4) for o in OVER)


def f_eff(f, L):
    return 1.0 - (1.0 - f) / (1.0 + L * N_REH)


def fs_list():
    return [f_eff(f, L) for f in FB for L in LS]


def run_cell(R, S, reps, seed, cell_id, tau=2.0, la=15, T_min=1400.0):
    E, k0 = p22.horizon(R, T_min)
    Y, eps = p22.make_events(np.random.default_rng([seed, cell_id, 1]), reps, E, R, tau)
    X = S * (Y - 0.5) + eps
    ev = slice(k0, E)
    prev = np.concatenate([np.zeros((reps, 1), dtype=Y.dtype), Y[:, :-1]], 1)
    out = {'persist': p22.pay(prev, Y)[:, ev].mean(1),
           'oracle': p22.pay(p22.oracle_decision(X, S), Y)[:, ev].mean(1)}
    ages = p22.PROD0 + (p22.PROD1 - p22.PROD0) * (np.arange(p22.K_AGES) + 0.5) / p22.K_AGES
    Ew = min(E, int(np.ceil(p22.SURV_YEARS / R)))
    kw = E - Ew
    off = min(k0, kw)
    frac = p22.solo_actfrac(X, Y, ages, R, la, off)
    out['solo'] = p22.pay(frac[:, k0 - off:], Y[:, k0:]).mean(1)
    fixed = {'null': np.zeros((reps, Ew)), 'persist': prev[:, kw:].astype(float),
             'oracle': p22.oracle_decision(X[:, kw:], S).astype(float), 'solo': frac[:, kw - off:]}
    fs = fs_list()
    pinst, alive, grow, names = p22.ledger_run(X, Y, R, fs, np.random.default_rng([seed, cell_id, 2]), k0, fixed, kappas=KAPS)
    out['inst'] = pinst
    out['alive'] = alive      # (variant, reps, arms): main, mild, capped
    out['growth'] = grow
    return out
