"""Unit tests for P21. Run: python -m pytest models/niche/test_p21.py -q (or python test_p21.py)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import p21, dig_p21

SHORT = dict(Y_burn=40, Y_break=10, Y_after=20)


def test_tide_series_is_physical():
    low, moon, season = p21.tide_cached()
    per_month = low.mean() * 29.53
    assert 5 <= per_month <= 16, per_month          # good lows on some days a month, not all
    assert set(np.unique(moon)) == set(range(8))
    # springs follow the moon: the best moon state beats the base rate clearly
    rates = [low[moon == k].mean() for k in range(8)]
    assert max(rates) > 1.5 * low.mean()


def test_world_candidates():
    W = p21.World(3, 60, 4, 3)
    assert W.n_cand == (2 + 4) * 8 + 1
    moon_best = W.true_prec[:8].max()
    other = W.true_prec[8:W.OWN]
    assert moon_best > W.base_rate + 0.1
    assert np.all(np.abs(other - W.base_rate) < 0.12)     # decoy and noise carry no tide
    # own-visit sign: P(open at t+L | open at t)
    op = W.open
    f = op[:-3]
    assert abs(W.true_prec[W.OWN] - op[3:][f].mean()) < 1e-9


def test_fires_matches_definition():
    W = p21.World(2, 30, 2, 1)
    c = 0 * 8 + 4
    f = W.fires(c, 100, 200)
    assert np.array_equal(f, (W.moon[100:200] == 4) & W.Vis[0, 100:200])


def test_no_learning_multiplier_trace_vs_decoy_without_traces():
    """With no traces laid, the trace and decoy arms are the same code path and the same draws."""
    W = p21.World(5, 70, 4, 3)
    a = p21.run(5, 'trace', world=W, p_lay=0.0, **SHORT)
    b = p21.run(5, 'decoy', world=W, p_lay=0.0, **SHORT)
    for k in ('pre_inc', 'post_inc', 'relight', 'pre_shared'):
        assert a[k] == b[k]


def test_convention_off_equals_between_moon_and_scrambled():
    W = p21.World(6, 70, 4, 3)
    a = p21.run(6, 'moon', world=W, p_conv_invent=0.0, **SHORT)
    b = p21.run(6, 'scrambled', world=W, p_conv_invent=0.0, **SHORT)
    assert a['post_inc'] == b['post_inc'] and a['pre_shared'] == b['pre_shared']


def test_arms_only_differ_in_what_is_added():
    for name, flags in p21.ARMS.items():
        assert set(flags) == {'lore', 'trace', 'conv'}


def test_every_arm_runs():
    W = p21.World(1, 70, 2, 7)
    for arm in p21.ARMS:
        for pr in (False, True):
            o = p21.run(1, arm, L=7, gmeet=0.5, world=W, priced=pr, **SHORT)
            assert 'relight' in o and o['pre_visits'] >= p21.DEFAULTS['explore'] - 1e-9


def test_priced_lore_never_holds_items_below_price():
    W = p21.World(4, 70, 2, 3)
    o = p21.run(4, 'lore', world=W, priced=True, **SHORT)
    assert o['pre_free'] >= 0


def test_gap_counting():
    assert dig_p21.gaps(np.array([0, 1000, 7000, 8000]), 9000) == 1
    assert dig_p21.gaps(np.array([0, 1000]), 9000) == 1          # open end
    assert dig_p21.gaps(np.array([0, 4000, 8000]), 8000) == 0
    assert dig_p21.gaps(np.array([]), 8000) == 1


def test_auc():
    assert dig_p21.auc([1, 1], [1, 1]) == 0.5
    assert dig_p21.auc([2, 3], [0, 1]) == 1.0


if __name__ == '__main__':
    for k, v in list(globals().items()):
        if k.startswith('test_'):
            v(); print('ok', k)
