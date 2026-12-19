import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e3, e3c

def test_defaults_reproduce_e3():
    for arm, k, m, f, sd in [('solo', 3, 1.0, 1.0, 1), ('solo', 5, 1.0, 1.0, 2), ('observe', 3, 1.2, 4.0, 3),
                             ('teach', 4, 2.0, 1.0, 4), ('teach', 5, 15.0, 0.0, 5), ('teach', 6, 104.0, 1.0, 6), ('teach', 4, 3.0, 4.0, 7)]:
        a = e3.run(arm=arm, k=k, m=m, f=f, seed=sd); b = e3c.run(arm=arm, k=k, m=m, f=f, seed=sd)
        assert a == b, (arm, k, m, f, sd, a, b)

def test_stored_e3_cells_reproduce():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'results', 'e3', 'e3_worlds.jsonl')
    n = 0
    for i, l in enumerate(open(p)):
        if i % 997: continue
        o = json.loads(l); t = {a: b for a, b in o['t'].items() if a != 'tag'}
        if o['t']['tag'] != 'main': continue
        r = e3c.run(**t); assert r['persist'] == o['r']['persist'] and abs(r['share_late'] - o['r']['share_late']) < 1e-5 and abs(r['net_late'] - o['r']['net_late']) < 1e-5, (t, r, o['r'])
        n += 1
    assert n >= 10, n

def test_traces_help():
    a = sum(e3c.run(ratchet=True, years=600, m=2.0, s=0.0, seed=i)['kh_late'] for i in range(1, 7))
    b = sum(e3c.run(ratchet=True, years=600, m=2.0, s=0.8, seed=i)['kh_late'] for i in range(1, 7))
    assert b > a, (a, b)

def test_shock_pre_identical_and_wipe():
    a = e3c.run(ratchet=True, years=1300, m=2.0, s=0.5, seed=3)
    b = e3c.run(ratchet=True, years=1300, m=2.0, s=0.5, seed=3, shock='crash')
    assert a['kh_dec'][:100] == b['kh_dec'][:100]
    assert b['min_active'] <= 8

def test_no_trace_cost_when_s0():
    assert e3c.run(ratchet=True, years=300, s=0.0, seed=2)['traces_made'] == 0

def test_place_capture_controls():
    for s in (0.0, 0.5):
        params = dict(ratchet=True, years=300, m=2, s=s, seed=101)
        fixed = e3c.run(**params)
        assert fixed == e3c.run(**params, trace_sites=12, portable_traces=True)
        if s == 0:
            assert fixed == e3c.run(**params, trace_sites=12)


if __name__ == '__main__':
    for kx, v in list(globals().items()):
        if kx.startswith('test_'): v(); print('ok', kx)
