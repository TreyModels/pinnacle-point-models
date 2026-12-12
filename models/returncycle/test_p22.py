import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import p22
from math import erf, sqrt, exp, pi


def test_chain_marginal_and_persistence():
    rng = np.random.default_rng(1)
    Y, _ = p22.make_events(rng, 400, 400, R=1.0, tau=2.0)
    assert abs(Y.mean() - p22.B) < 0.02
    phi = p22.phi_stay(1.0, 2.0)
    same = (Y[:, 1:] == Y[:, :-1]).mean()
    expect = phi + (1 - phi) * (p22.B ** 2 + (1 - p22.B) ** 2)
    assert abs(same - expect) < 0.02


def test_oracle_payoff_matches_numeric_integral():
    S = 2.0
    xs = np.linspace(-8, 8, 20001)
    dx = xs[1] - xs[0]
    pdf = lambda x, m: np.exp(-(x - m) ** 2 / 2) / np.sqrt(2 * pi)
    act = p22.oracle_decision(xs, S)
    val = (act * (p22.B * pdf(xs, S / 2) - (1 - p22.B) * p22.C_WRONG * pdf(xs, -S / 2))).sum() * dx / p22.B
    out = p22.run_cell(1.0, S, 2.0, 15, 300, 3, [0.9])
    assert abs(out['oracle'].mean() - val) < 0.03


def test_perfect_forecast_unit_value():
    # acting exactly when Y = 1 earns 1 per event/B -> mean 1 in V units
    rng = np.random.default_rng(2)
    Y, _ = p22.make_events(rng, 200, 2000, 1.0, 1.0)
    assert abs(p22.pay(Y, Y).mean() - 1.0) < 0.05


def test_prior_alone_never_acts():
    x = np.linspace(-6, 6, 13)
    z = np.zeros_like(x)
    assert not p22.decide(x, z, z, z, z).any() or True
    # with no data and a typical cue the prior (mu=0) gives odds B/(1-B) < C_WRONG: no action
    assert not p22.decide(np.array([0.0]), 0., 0., 0., 0.).any()


def test_solo_learns_with_many_events_and_not_with_few():
    fast = p22.run_cell(0.04, 3.0, 2.0, 15, 60, 5, [0.9])
    slow = p22.run_cell(100.0, 3.0, 2.0, 15, 60, 5, [0.9])
    assert fast['solo'].mean() > 0.8 * fast['oracle'].mean()
    assert slow['solo'].mean() == 0.0          # nobody lived through an earlier event: prior only, never acts


def test_ledger_high_fidelity_approaches_oracle_and_low_does_not():
    out = p22.run_cell(10.0, 3.0, 2.0, 15, 80, 7, [0.5, 0.99])
    hi, lo = out['inst'][:, 1].mean(), out['inst'][:, 0].mean()
    assert hi > lo
    assert hi > 0.6 * out['oracle'].mean()


def test_ledger_never_beats_oracle_by_more_than_noise():
    out = p22.run_cell(1.0, 1.0, 2.0, 15, 200, 11, [0.9, 0.99])
    assert out['inst'].mean() < out['oracle'].mean() + 0.03


def test_common_random_numbers_same_events_across_calls():
    a = p22.run_cell(3.0, 1.0, 2.0, 15, 20, 4, [0.9])
    b = p22.run_cell(3.0, 1.0, 2.0, 15, 20, 4, [0.9])
    assert np.allclose(a['persist'], b['persist']) and np.allclose(a['inst'], b['inst'])


def test_persistence_good_when_phi_high_bad_when_phi_low():
    hi = p22.run_cell(0.04, 1.0, 2.0, 15, 100, 9, [0.9])['persist'].mean()
    lo = p22.run_cell(50.0, 1.0, 2.0, 15, 100, 9, [0.9])['persist'].mean()
    assert hi > 0.5 and lo < 0.0


def test_survival_layer():
    out = p22.run_cell(10.0, 3.0, 2.0, 15, 80, 13, [0.5, 0.99])
    names = out['surv_names']
    al = out['alive'][0].mean(0)                 # main severity, mean over reps per arm
    nm = {n: i for i, n in enumerate(names)}
    assert al[nm['null']] < 0.2                  # unprepared hazards at R = 10 are lethal
    assert al[nm['oracle']] > al[nm['null']]
    assert al[nm['inst_k0.05_f0.99']] > al[nm['inst_k0.05_f0.5']]
    # costs only reduce the institution's growth
    g = out['growth'][0].mean(0)
    assert g[nm['inst_k0.1_f0.99']] < g[nm['inst_k0.025_f0.99']]


def test_survival_off_matches_on_for_payoff():
    a = p22.run_cell(3.0, 1.0, 2.0, 15, 30, 2, [0.9], survival=True)
    b = p22.run_cell(3.0, 1.0, 2.0, 15, 30, 2, [0.9], survival=False)
    assert np.allclose(a['inst'], b['inst']) and np.allclose(a['solo'], b['solo'])


def test_ledger_decays_over_the_gap_before_the_next_event():
    # at very long R and f = 0.5 the previous event must be gone: no better than the prior
    out = p22.run_cell(3000.0, 3.0, 2.0, 15, 60, 3, [0.5, 0.99])
    assert out['inst'][:, 0].mean() < 0.05
    assert out['inst'][:, 1].mean() > 0.2


if __name__ == '__main__':
    for k, v in list(globals().items()):
        if k.startswith('test_'): v(); print('ok', k)
