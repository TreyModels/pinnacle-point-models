"""Unit tests for P21. Run: python3 models/niche/test_p21.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p21


def test_environment_spring_neap_and_moon():
    g, moon, dec = p21.environment(19, 3)
    st = moon[moon >= 0]
    assert (st != 0).all()                          # new moon is never seen
    assert set(np.unique(st)) == set(range(1, 8))
    assert set(np.unique(dec[dec >= 0])) == set(range(8))
    assert 0.15 < g.mean() < 0.45                   # good shore days: tide and calm sea


def test_fire_mask_is_lead_shifted_sign():
    g, moon, dec = p21.environment(3, 4)
    for L in (1, 3, 7, 14):
        F = p21.fire_masks(moon, dec, 365, L)
        for k in (2, 4):
            assert np.array_equal(F[k], moon[365 - L:365 - L + 365] == k)
            assert np.array_equal(F[8 + k], dec[365 - L:365 - L + 365] == k)


def test_works_table_moon_not_decoy():
    for L in (1, 3, 7, 14):
        w, prec, base = p21.works_table(L, 1, 3.0)
        assert w[:8].sum() >= 1                     # some moon shape works at every lead
        assert w[8:].sum() == 0                     # the drifting decoy never works over 19 years
        assert not w[0]                             # the unseen new moon never fires
    w, prec, base = p21.works_table(1, 1, 3.0)
    assert w[4]                                     # full moon -> next day spring low


def test_tide_test_power_and_false_positives():
    rng = np.random.default_rng(0)
    g, moon, dec = p21.environment(3, 5)
    w, prec, base = p21.works_table(3, 5, 3.0)
    F = p21.fire_masks(moon, dec, 365, 3); gy = g[365:730]
    best = 0.0
    for good in np.where(w)[0]:
        nf = np.full(4000, F[good].sum()); sg = np.full(4000, (F[good] & gy).sum())
        ok, gain = p21.tide_test(nf, sg, 1.0, 3.0, rng); best = max(best, ok.mean())
    nfn = rng.binomial(365, 1 / 8, 4000); sgn = rng.binomial(nfn, gy.mean())
    okn, _ = p21.tide_test(nfn, sgn, 1.0, 3.0, rng)
    assert best > 0.5 and okn.mean() < 0.1         # a working cue usually passes; a noise sign rarely does


def test_persistence_needs_a_visit():
    L = 3; gy = np.zeros(365, bool); gy[10] = True; gy[13] = True; gy[16] = False
    base = np.zeros((2, 365), bool); base[0, 10] = True        # band 0 went on day 10; band 1 never went
    pres = p21.persist(base, np.zeros((2, L), bool), np.zeros(L, bool), gy, np.array([True, True]), L)
    assert pres[0, 13] and pres[0, 16] and not pres[0, 19]       # 10 good -> 13 good -> 16 bad -> stop
    assert not pres[1].any()                                     # no visit, no knowledge of the tide
    pres2 = p21.persist(base, np.zeros((2, L), bool), np.zeros(L, bool), gy, np.array([False, False]), L)
    assert np.array_equal(pres2, base)                           # habit off when its record does not pay


def test_schedules():
    P = dict(p21.DEFAULTS)
    s = p21.schedule(P, None)
    assert len(s) == 800 and s[:400].all() and not s[400:500].any() and s[500:].all()
    P.update(sched='long', Ylong=20000, seed=3)
    s1 = p21.schedule(P, None); s2 = p21.schedule(P, None)
    assert len(s1) == 20000 and np.array_equal(s1, s2) and 0.2 < s1.mean() < 0.8


def test_dig_filter():
    rng = np.random.default_rng(1)
    need = np.ones(30000, np.int8); prac = np.ones(30000, np.int8)
    assert p21.dig(prac, need, 100, rng)[0] == 0                 # continuous, well sampled: no gap
    prac2 = prac.copy(); prac2[10000:20000] = 0
    assert p21.dig(prac2, need, 100, rng)[0] >= 1                # a real 10,000-year gap is seen
    gaps = [p21.dig(prac, need, 3, rng)[0] for _ in range(200)]
    assert np.mean(gaps) > 0.3                                   # three layers make false gaps


def test_runs_all_arms_and_deterministic():
    for arm in p21.ARMS:
        for slots in ('priced', 'fixed'):
            o = p21.run(arm=arm, slots=slots, Y0=60, BREAK=20, YRET=40, M=64, seed=2)
            s = p21.summarize(o)
            assert len(o['prac']) == 120 and s['censor'] == 40
    a = p21.summarize(p21.run(arm='lore', Y0=60, BREAK=20, YRET=40, M=64, seed=5))
    b = p21.summarize(p21.run(arm='lore', Y0=60, BREAK=20, YRET=40, M=64, seed=5))
    assert a == b


def test_no_marks_or_stories_outside_their_arms():
    for arm in ('baseline', 'moon', 'scrambled'):
        o = p21.run(arm=arm, Y0=80, BREAK=20, YRET=20, M=64, seed=3)
        assert o['ntrace'].sum() == 0 and o['tstory'].sum() == 0
    o = p21.run(arm='baseline', Y0=80, BREAK=20, YRET=20, M=64, seed=3)
    assert o['nconv_work'].sum() == 0
    o = p21.run(arm='trace', Y0=150, BREAK=20, YRET=20, M=64, seed=3)
    assert o['ntrace'].max() > 0


def test_break_kills_head_knowledge_in_baseline():
    o = p21.run(arm='baseline', Y0=150, BREAK=100, YRET=10, M=64, seed=4)
    assert o['prac'][100:150].any()            # it was lit before the break
    assert o['ntide_rule'][249] == 0           # nobody holds a tide rule after 100 years without the shore


def test_p21_stored_world_reproduces():
    """Defaults (q_name = 1, mark_noise = 0) must reproduce stored P21 worlds, including marks arms."""
    import json
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'results', 'p21', 'p21_worlds.jsonl')
    want = {('trace', 64), ('decoy', 64), ('trace', 1024)}
    seen = set(); n = 0
    for line in open(path):
        d = json.loads(line); t = d['task']
        key = (t['arm'], t['M'])
        if t['kind'] == 'break' and key in want and key not in seen and t['L'] == 3 and t['slots'] == 'priced' and t['G_meet'] == 1.0 and t['seed'] == 1:
            seen.add(key)
            kw = {k: v for k, v in t.items() if k != 'kind'}
            r = p21.summarize(p21.run(**kw))
            for k in ('relight', 'censor', 'lit_pre', 'shared_ss', 'food_ss', 'ntrace_pre', 'ntrace_ret'):
                assert r[k] == d[k] or abs(r[k] - d[k]) < 1e-9, (t, k, r[k], d[k])
            n += 1
    assert n == len(want)


def test_mark_options():
    a = p21.summarize(p21.run(arm='trace', Y0=150, BREAK=20, YRET=20, M=64, seed=3))
    b = p21.summarize(p21.run(arm='trace', Y0=150, BREAK=20, YRET=20, M=64, seed=3, q_name=1.0, mark_noise=0.0))
    assert a == b
    o = p21.run(arm='trace', Y0=150, BREAK=20, YRET=20, M=64, seed=3, q_name=0.0)
    assert o['ntrace'].max() > 0                       # marks exist, but name nothing (place marks)
    o = p21.run(arm='trace', Y0=150, BREAK=20, YRET=20, M=64, seed=3, q_name=0.3, mark_noise=0.5)
    assert o['ntrace'].max() > 0


if __name__ == '__main__':
    for k, v in list(globals().items()):
        if k.startswith('test_'): v(); print('ok', k)
