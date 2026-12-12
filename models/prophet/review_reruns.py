"""Review reruns (12 Dec 2026): the cells behind every published P7 to P16 claim, typed-in vs earned pay-off.
One job queue in priority order; each finished job is appended to OUT as one JSON line, so a partial run is usable.
Modes: 'typed' (original pay-off, f0 bug fixed), 'earned' (earned.py, 1-day moon-reading error), 'earned0' (perfect reader),
'earnedcal' (earned, and in the residence model a full holder expects the shore week from moon phase and season).
Usage: python3 review_reruns.py WORKERS OUT.jsonl [skip_done]"""
import json, os, sys, time, itertools, multiprocessing as mp, warnings
warnings.filterwarnings('ignore')
import numpy as np
import prophet as P

A7 = {'impossible': dict(possible=False), 'possible': dict(), 'possible_ritual': dict(ritual=True),
      'possible_notribute': dict(tribute=0.0), 'possible_ritual_notribute': dict(ritual=True, tribute=0.0)}
A8 = {'impossible': dict(possible=False), 'none': dict(), 'open_ritual': dict(ritual=True), 'secret_rite': dict(secret=True),
      'none+lore': dict(lore=True), 'open_ritual+lore': dict(ritual=True, lore=True), 'secret_rite+lore': dict(secret=True, lore=True),
      'none+weaklore': dict(lore=True, lam=1.0), 'secret_rite+weaklore': dict(secret=True, lore=True, lam=1.0)}
A9 = P.ARMS
RES = dict(f0=0.1, secret=True, lore=True, lam=1.0, delta=0.02, residence=True)
AR = {'inland_only': dict(noshore=True, possible=False), 'shore_no_calendar': dict(possible=False), 'shore_calendar': dict(possible=True)}
SCH = {'none': (0, 0, 0.0), **{'gap%d_dur%d_cut%d' % (R, D, int(c * 100)): (R, D, c) for (R, D) in ((1500, 200), (1500, 1300), (5000, 1300)) for c in (0.3, 0.5)}}
WBASE = dict(secret=True, lore=True, lam=1.0, delta=0.02, Y=3000)


def p7(mode, N=12):
    return [('p7', mode, (s, f0, rr, a, sd), dict(s=s, seed=sd, f0=f0, r=(0.02, 0.03, rr, rr), payoff=mode, **A7[a]))
            for s in ('3.0', '4.5') for f0 in (0.05, 0.15) for rr in (0.0005, 0.002) for a in A7 for sd in range(N)]
def p8(mode, N=12):
    return [('p8', mode, (s, 0.05, rr, a, sd), dict(s=s, seed=sd, f0=0.05, r=(0.02, 0.03, rr, rr), payoff=mode, **A8[a]))
            for s in ('3.0', '4.5') for rr in (0.0005, 0.002) for a in A8 for sd in range(N)]
def p9(mode, N=12):
    return [('p9', mode, (s, 0.05, rr, a, sd), dict(s=s, seed=sd, f0=0.05, r=(0.02, 0.03, rr, rr), payoff=mode, **A9[a]))
            for s in ('3.0', '4.5') for rr in (0.0005, 0.002) for a in A9 for sd in range(N)]
def p11(mode, fids=(0.05, 0.1), costs=(0.3,), zpd=False, N=12):
    J = []
    for s, f0, c, w, poss, sd in itertools.product(('3.0', '4.5'), fids, costs, (6, 10, 14, 20, 'evolve'), (True, False), range(N)):
        kw = dict(WBASE, s=s, f0=f0, c_lab=c, possible=poss, seed=7000 + sd, payoff=mode, zpd=zpd)
        kw.update(dict(window=0, evolve=True) if w == 'evolve' else dict(window=w))
        J.append(('p12' if zpd else 'p11', mode, (s, f0, c, w, poss, sd), kw))
    return J
def p13(mode, ratios=('3.0',), N=10):
    return [('p13', mode, (s, q, a, poss, sd), dict(RES, s=s, q_shore=q, a_in=a, possible=poss, seed=9000 + sd, Y=1500, payoff=mode))
            for s in ratios for q in (0.0, 0.05, 0.1, 0.15, 0.2, 0.3) for a in (0.0, 0.25) for poss in (True, False) for sd in range(N)]
def p14(mode, N=10):
    return [('p14', mode, (s, I, sd_, arm, sd), dict(RES, s=s, q_shore=0.10, a_in=0.25, I_in=I, sd_in=sd_, seed=9500 + sd, Y=1500, payoff=mode, **AR[arm]))
            for s in ('1.5', '3.0') for I in (0.7, 0.85, 1.0) for sd_ in (0.0, 0.2) for arm in AR for sd in range(N)]
def p15(mode, fids=(0.05,), N=8):
    J = []
    for f0, sch, arm, sd in itertools.product(fids, SCH, AR, range(N)):
        R, D, c = SCH[sch]
        J.append(('p15', mode, (f0, sch, arm, sd), dict(RES, s='3.0', f0=f0, q_shore=0.10, a_in=0.25, shock_R=R, shock_D=D, shock_cut=c,
                                                          seed=9900 + sd, Y=6000, payoff=mode, **AR[arm])))
    return J
def p10(mode, idx):
    return [('p10', mode, (i,), dict(i=i)) for i in idx]
def p16(tag, rungs=('0', '1', '2', '3', '4'), ss=(3.0, 4.5), seeds=range(1, 7), **kw):
    return [('p16', tag, (r, s, sd, json.dumps(kw, sort_keys=True)), dict(rung=r, d=1.0, s=s, seed=sd, Y=3000, **kw))
            for r in rungs for s in ss for sd in seeds]


def queue():
    J = []
    # 0. reproduction checks: typed pay-off, default flags, against the stored JSON
    J += [x for x in p9('typed', 2) if x[2][3] in ('secret+weaklore_d0.02', 'secret+weaklore_d0.05')]
    J += [x for x in p14('typed', 1) if x[2][1] == 1.0 and x[2][2] == 0.0]
    J += [x for x in p13('typed', N=1) if x[2][1] == 0.1]
    # 1. headline cells
    J += p9('earned') + p14('earned')
    # 2. P16 core sweep: eye error (cut-offs come free from every run)
    for eye in (1.0, 0.5, 2.0, 0.75, 1.5): J += p16('eye', eye=eye)
    # 3. P7, P8 (P8 lore arms no longer reproduce exactly with the current code, so P8 typed is rerun too)
    J += p7('earned') + p8('earned') + p8('typed')
    # 4. P15 (chart 13 setting), P13 (3x), P12 and P11 (site settings)
    J += p15('earned') + p13('earned') + p11('earned', zpd=True) + p11('earned')
    # 5. P16: own correction, the control that can fail, counting without its reading-error cut
    for own in (0.0, 0.03, 0.3): J += p16('own', own=own)
    J += p16('herd2', ss=(3.0,), skill='herd2') + p16('tide_eye', sd_rule='eye') + p16('herd2_eye', ss=(3.0,), skill='herd2', sd_rule='eye')
    for own in (0.0, 0.03, 0.3): J += p16('own_counting_off', sd_rule='eye', own=own, rungs=('1', '2', '4'))
    # 6. perfect-reader version of the headline cells
    J += p9('earned0') + p14('earned0')
    # 7b. residence models with the calendar expectation (no knowledge of the actual coming week)
    J += p14('earnedcal') + p13('earnedcal') + p15('earnedcal')
    # 7. P10: first 600 of the 3,000 published draws, f0 bug fixed, typed and earned
    J += p10('typed', range(600)) + p10('earned', range(600))
    # 8. extras if time allows
    J += p15('earned', fids=(0.1,)) + p13('earned', ratios=('4.5',)) + p7('earned0') + p8('earned0') + p10('typed', range(600, 1200)) + p10('earned', range(600, 1200))
    return J


DRAWS = None
def one(j):
    global DRAWS
    tag, mode, key, kw = j; t = time.time()
    if tag == 'p16':
        import medium as md
        kw = dict(kw); o = md.run(kw.pop('rung'), kw.pop('d'), kw.pop('s'), **kw)
    elif tag == 'p10':
        import mc_prophet as M
        if DRAWS is None: DRAWS = M.draws(3000)
        i = kw['i']; q = dict(DRAWS[i]); rr = q.pop('rr'); q['r'] = (0.02, 0.03, rr, rr)
        o = P.run(seed=5000 + i, Y=2000, payoff=mode, **q); c = P.run(seed=5000 + i, Y=2000, possible=False, payoff=mode, **q)
        o['pop_gain'] = o['pop'] - c['pop']; o['food_gain'] = o['gain'] - c['gain']
    else:
        o = P.run(**kw)
    return dict(tag=tag, mode=mode, key=list(key), sec=round(time.time() - t, 1), out=o)


if __name__ == '__main__':
    W, OUT = int(sys.argv[1]), sys.argv[2]
    J = queue()
    if os.path.exists(OUT) and len(sys.argv) > 3:
        done = {(r['tag'], r['mode'], json.dumps(r['key'])) for r in map(json.loads, open(OUT))}
        J = [j for j in J if (j[0], j[1], json.dumps(list(j[2]))) not in done]
    print(len(J), 'jobs', time.strftime('%H:%M:%S'), flush=True)
    with mp.get_context('fork').Pool(W) as pool, open(OUT, 'a') as f:
        for k, r in enumerate(pool.imap_unordered(one, J, chunksize=1)):
            f.write(json.dumps(r) + '\n'); f.flush()
            if k % 100 == 99: print(k + 1, time.strftime('%H:%M:%S'), flush=True)
    print('done', time.strftime('%H:%M:%S'), flush=True)
