import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rc


def test_deterministic():
    a = rc.run(regime='coast', seed=3, years=500, crash_year=400); b = rc.run(regime='coast', seed=3, years=500, crash_year=400)
    assert a == b


def test_bounds():
    r = rc.run(regime='river', seed=2, years=500, crash_year=400, s=0.4, inv=3)
    assert 0 <= r['peak'] <= 10 and 0 <= r['kept'] <= r['peak']


def test_single_band_matches_e3c_scale():
    # one band of 25, no contact: E3c reports K_kept about 3 at m=2, s=0 and about 7 at s=0.5
    k0 = np.mean([rc.run(B=1, S=25, m=2, s=0, seed=i, years=1000, crash=0)['kept'] for i in range(1, 9)])
    k5 = np.mean([rc.run(B=1, S=25, m=2, s=0.5, seed=i, years=1000, crash=0)['kept'] for i in range(1, 9)])
    assert 2 <= k0 <= 4.5 and 5.5 <= k5 <= 8.5, (k0, k5)


def test_isolation_shock_counted():
    r = rc.run(regime='coast', shock_rate=0.05, seed=1, years=700, crash_year=600)
    assert r['iso_frac'] > 0
if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'): f(); print('ok', n)
