import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clock

def test_perfect_meets_every_interval():
    sc = clock.simulate('perfect', 60, 0, 0, 1, bg=0.0, Y=100)
    assert abs(sc['nmeet'].mean() - 365 / 60) < 0.3          # every band meets 365/T days a year
    assert sc['hits'] == sc['attempts']

def test_none_is_background_only():
    sc = clock.simulate('none', 60, 0, 0, 1, bg=0.05, Y=2000)
    pairs = len(set(k for y in sc['pairs'] for k in y))
    assert 8 < pairs < 30
    assert 0.04 < sc['nmeet'].sum() / 2000 / pairs / 2 < 0.06     # about bg meetings per pair per year (each counted for 2 bands)

def test_no_error_local_and_moon_match_perfect_at_short_T():
    for r in ('local', 'moon'):
        sc = clock.simulate(r, 30, 0, 0, 2, bg=0.0, Y=100)
        assert sc['hits'] / sc['attempts'] > 0.95, r

def test_error_hurts_local_at_long_T_not_moon():
    a = clock.metrics(clock.simulate('local', 240, 0.002, 0.005, 3, Y=600))['hit']
    b = clock.metrics(clock.simulate('moon', 240, 0.002, 0.005, 3, Y=600))['hit']
    assert b > a + 0.2

def test_local_failure_grows_with_T():
    h = [clock.metrics(clock.simulate('local', T, 0.002, 0.005, 4, Y=600))['hit'] for T in (30, 240, 1920)]
    assert h[0] > h[1] > h[2] or h[0] > h[2] + 0.2

def test_no_schedule_reproduces_p19():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cult_network'))
    import cult, cult_clock
    a = cult.World(arm='none', seed=2, n_d=200, B=10, contact_mult=0.25, Y=200).run()
    b = cult_clock.World(arm='none', seed=2, n_d=200, B=10, contact_mult=0.25, Y=200).run()
    assert all(a[k] == b[k] or a[k] != a[k] for k in a)

def test_more_meetings_buffer_mortality():
    import cult_clock
    lo = clock.simulate('none', 60, 0, 0, 1, Y=60); hi = clock.simulate('perfect', 15, 0, 0, 1, Y=60)
    m = [cult_clock.World(arm='none', seed=1, n_d=200, B=10, contact_mult=0.25, Y=60, sched=s).run()['md_mean'] for s in (lo, hi)]
    assert m[1] < m[0]

if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'): f(); print('ok', n)
