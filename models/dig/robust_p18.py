"""Post-hoc robustness (added after seeing results): force layer breaks at empty spells >= 1 kyr."""
import json, os, sys
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
import run_p18 as R

HB = {'hiatus_break': 1.0}
if __name__ == '__main__':
    out = {}
    with Pool(os.cpu_count()) as pool:
        R.SEED[0] = 900000
        for k in 'abc':
            rs = R.batch(pool, [k], 'prior', dict(R.MID_EFFORT, **HB), 2000)
            out['verdict_' + k] = dict(P2=R.p2(rs), P2_s2=R.p2(rs, 'n_gap_s2'))
            print(k, out['verdict_' + k], flush=True)
        for name, fx in [('mid', dict(R.MID_EFFORT)), ('30x4_L40_e02', dict(n_sites=30, vol_med=1.26, layers_med=40,
                          date_err=0.02)), ('80x16_L100_e02', dict(n_sites=80, vol_med=5.06, layers_med=100,
                          date_err=0.02))]:
            d = R.disc_cell(pool, dict(fx, **HB), 1000)
            d.pop('weights')
            out['disc_' + name] = d
            print(name, {k: round(v, 3) for k, v in d.items()}, flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(__file__), '..', '..', 'results', 'p18_robust.json'), 'w'), indent=1)
