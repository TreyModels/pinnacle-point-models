"""Unit tests for P20. Run: python -m pytest models/numeracy/test_p20.py (or python test_p20.py)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p20

def _tab(seed=5, y=3, **kw):
    W = p20.World(np.random.default_rng(seed), **kw)
    g0, o0 = W.year(y - 1); g1, o1 = W.year(y)
    return p20.YearTable(g1, o1, o0, g0, 0.05)

def test_tide_spring_neap():
    ok, el, mo = p20.daily_tide()
    st = (((el + 22.5) % 360) // 45).astype(int)
    spring = ok[(st == 0) | (st == 4)].mean(); neap = ok[(st == 2) | (st == 6)].mean()
    assert spring > 0.8 and neap < 0.15

def test_rule_ids_roundtrip():
    r = p20.NSIGN + (p20.S_MOON * p20.NK + 4) * p20.LMAX + (16 - 1)
    assert p20.rule_L(r) == 16 and p20.rule_stream(r) == p20.S_MOON
    assert p20.rule_L(5) == 0 and p20.rule_stream(5) == 0
    assert list(p20.need_level([0, 3, 4, 5, 6, 10, 11, 27, 28])) == [0, 0, 1, 1, 2, 2, 3, 3, 4]

def test_count_rule_fires_L_after_anchor():
    Y = _tab()
    r = p20.NSIGN + (p20.S_MOON * p20.NK + 4) * p20.LMAX + (5 - 1)
    f, sp = Y.rule(r)
    a = Y.A[p20.S_MOON * p20.NK + 4, p20.LEAD - 5:p20.LEAD - 5 + p20.YD]
    assert np.array_equal(f, a) and f.sum() >= 6

def test_full_moon_sign_passes_away_and_swapped_decoy_fails():
    rng = np.random.default_rng(0)
    tests = {}
    for tag, sm, sd in (('base', 0, 0), ('moon7', 7, 0), ('decoy7', 0, 7)):
        W = p20.World(np.random.default_rng(11)); W.rng = np.random.default_rng(99)
        g0, o0 = W.year(7, sm, sd); g1, o1 = W.year(8, sm, sd); tests[tag] = p20.YearTable(g1, o1, o0, g0, 0.05)
    ff = lambda tag, rids: tests[tag].stats(rids)
    full = [p20.S_MOON * p20.NK + 4]
    F, SP = ff('base', full)
    assert p20.away(F, SP, tests['base'].g, 1/3)[0]
    assert p20.swapped(ff, full)
    decoy = [p20.S_DECOY * p20.NK + k for k in (0, 1)]
    assert not p20.swapped(ff, decoy)
    noise = [3 * p20.NK + 2]
    F, SP = ff('base', noise)
    assert not p20.away(F, SP, tests['base'].g, 1/3)[0]

def test_slip_spreads_long_counts():
    k, r = p20.kernel(16, 0.05); assert r >= 2 and abs(k.sum() - 1) < 1e-9
    k, r = p20.kernel(3, 0.05); assert r == 0

def test_run_short_all_arms():
    for arm in ('tides', 'shared', 'decoupled'):
        o = p20.run(Y=120, arm=arm, seed=2, cult='on', nut=0.1)
        assert 'stable_share' in o and o['Gstar'] > 0

if __name__ == '__main__':
    for k, v in list(globals().items()):
        if k.startswith('test_'): v(); print('ok', k)
