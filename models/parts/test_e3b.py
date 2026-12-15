import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e3, e3b

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
STORED = os.path.join(ROOT, 'results', 'e3', 'e3_worlds.jsonl')

def test_stored_e3_cells_reproduce():
    """Default e3b.run (no network) must equal stored E3 cells, field for field."""
    want = {('teach', 4, 3.0, 1.0, 1), ('teach', 5, 2.0, 1.0, 2), ('solo', 4, 1.0, 1.0, 1), ('observe', 3, 1.2, 4.0, 1), ('teach', 3, 3.0, 0.0, 2)}
    seen = 0
    for l in open(STORED):
        o = json.loads(l); t = o['t']
        if t['tag'] == 'main' and (t['arm'], t['k'], t['m'], t['f'], t['seed']) in want:
            kw = {a: b for a, b in t.items() if a != 'tag'}
            assert e3b.run(**kw) == o['r'], t; seen += 1
    assert seen == len(want)

def test_lone_network_equals_e3_chain():
    for k in (4, 5):
        a = e3.run('teach', k=k, m=3, seed=3)
        b = e3b.run('teach', m=3, seed=3, net=e3b.make_network(k, 0, 0.0), carry=False)
        assert a == {x: b[x] for x in a}

def test_m1_equals_solo_in_network():
    n = e3b.make_network(5, 2, 0.5)
    assert e3b.run('teach', m=1, seed=2, net=n)['share_late'] == e3b.run('solo', seed=2, net=n)['share_late']

def test_standalone_payoff_helps_bow():
    a = sum(e3b.run('teach', m=2, seed=s, net=e3b.make_network(6, 0, 0.0), early_stop=True)['persist'] for s in range(1, 7))
    b = sum(e3b.run('teach', m=2, seed=s, net=e3b.make_network(6, 0, 5.0), early_stop=True)['persist'] for s in range(1, 7))
    assert b > a

def test_zero_payoff_component_not_learned_alone():
    """With b = 0 and only the bow, a component is held exactly when the bow is held."""
    n = e3b.make_network(4, 0, 0.0)
    r = e3b.run('teach', m=3, seed=1, net=n, start='empty', years=200)
    assert abs(r['comp']['cord'] - r['prod']['bow']['share_late']) < 1e-12

def test_network_shape():
    n = e3b.make_network(6, 3, 1.0)
    names = [x['name'] for x in n]
    assert names[-4:] == ['bow', 'net', 'snare', 'spear'] and set(names[:-4]) == {'cord', 'shaft', 'stave', 'point', 'adhesive'}
    assert [x for x in n if x['name'] == 'bow'][0]['req'] == ['cord', 'shaft', 'stave', 'point']

def test_drop_removes_product():
    n = e3b.make_network(5, 3, 2.0)
    r = e3b.run('teach', m=2, seed=1, net=n, drop='net', drop_year=300, years=600)
    assert r['prod']['net']['share_late'] == 0.0

if __name__ == '__main__':
    c = 0
    for k, v in list(globals().items()):
        if k.startswith('test_'): v(); c += 1; print('ok', k)
    print(c, 'tests pass')
