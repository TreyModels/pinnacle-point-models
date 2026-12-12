import e3, numpy as np
def test_k1_solo_persists():
    r = e3.run('solo', k=1, seed=1); assert r['persist']
def test_hopeless_chain_dies_solo():
    r = e3.run('solo', k=8, seed=1); assert not r['persist'] and r['share_late'] < 0.5
def test_teach_helps_monotone():
    a = np.mean([e3.run('teach', k=5, m=1, seed=s)['share_late'] for s in range(1, 9)])
    b = np.mean([e3.run('teach', k=5, m=1000, seed=s)['share_late'] for s in range(1, 9)])
    assert b > a
def test_m1_equals_solo():
    assert e3.run('teach', k=4, m=1, seed=3) == e3.run('solo', k=4, seed=3)
def test_no_cost_no_quit():
    r = e3.run('solo', k=2, c_step=0.0, seed=2); assert r['quit_end'] == 0
def test_cost_accounting():
    r = e3.run('solo', k=1, seed=1); assert r['net_late'] <= 20.0

if __name__ == '__main__':
    n = 0
    for k, v in list(globals().items()):
        if k.startswith('test_'): v(); n += 1; print('ok', k)
    print(n, 'tests pass')
