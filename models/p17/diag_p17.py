"""Exploratory diagnostic (added after seeing results, not pre-registered): why does Own relight slower?
At the moment the need returns (K=4, open, L=100), and one and five years later, count per adult:
believed slots, empty slots, slots on each result, and whether the true (moon, shellfish) pair is tracked."""
import json, os, copy
import numpy as np
import p17
from p17 import Sim, TIDE, R, pair, MOON


def snap(sim):
    out = {}
    bel = sim.believed()
    ad = sim.adults()
    for a in sim.arms:
        ii = np.where(sim.arm == a)[0]
        m = ad[ii]
        ps = sim.ps[ii]
        res = np.where(ps >= 0, np.clip(ps, 0, None) % R, -1)
        row = dict(believed=float(bel[ii][m].sum(1).mean()), empty=float((ps[m] < 0).sum(1).mean()))
        for r, nm in enumerate(['shore', 'night', 'fish', 'honey', 'rain']):
            row['slots_' + nm] = float((res[m] == r).sum(1).mean())
        row['true_pair_tracked_share'] = float((ps[m] == pair(MOON, TIDE)).any(1).mean())
        out[p17.ARM_NAMES[a]] = row
    return out


if __name__ == '__main__':
    sim = Sim(W=20, seed=4242, arms=(0, 1, 2, 4), K=4)
    for _ in range(150 * 365):
        sim.step()
    res = {'end_burnin': snap(sim)}
    sim.need[:, TIDE] = False
    for _ in range(100 * 365):
        sim.step()
    sim.need[:, TIDE] = True
    res['return'] = snap(sim)
    for y in (1, 5):
        while sim.t < (250 + y) * 365:
            sim.step()
        res['return+%dy' % y] = snap(sim)
    out = os.path.join(os.path.dirname(__file__), '..', '..', 'results', 'p17', 'diag_slots.json')
    json.dump(res, open(out, 'w'), indent=1)
    for k, v in res.items():
        print(k)
        for a, row in v.items():
            print('  ', a, {kk: round(vv, 2) for kk, vv in row.items()})
