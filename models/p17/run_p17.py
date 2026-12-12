"""Run P17 experiments. Usage:
  python3 run_p17.py calib            # pre-registered calibration (nothing arm only, no break)
  python3 run_p17.py A                # Test A grid
  python3 run_p17.py B                # Test B grid
  python3 run_p17.py sens             # sensitivity rows
Raw output: results/p17/raw/*.json (one file per job)."""
import sys, os, json, copy, time, itertools
import numpy as np
from multiprocessing import Pool
import p17
from p17 import Sim, TIDE, NIGHT, pair, MOON, R

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
RAW = os.path.join(ROOT, 'results', 'p17', 'raw')
os.makedirs(RAW, exist_ok=True)

BURN = 150          # years of need before the break
CAP = 200           # years after need returns before a world is censored
TEST_EVERY = 91     # days between concept-test rounds
BREAKS = (25, 50, 100, 200)
KS = (1, 2, 4, 8, 16)
W_A = 30            # worlds per batch
BATCHES_A = 2       # batches per cell -> 60 worlds per cell


def run_days(sim, years):
    for _ in range(int(round(years * 365))):
        sim.step()


def story_stats(sim):
    own = np.where(sim.arm == 1)[0]
    out = []
    for i in own:
        alive = sim.age[i] >= 10
        mem = sim.mem[i][alive]
        true_ = (mem == pair(MOON, TIDE)).any(1).mean()
        tide_any = ((mem >= 0) & (mem % R == TIDE)).any(1).mean()
        tide_false = ((mem >= 0) & (mem % R == TIDE) & (mem != pair(MOON, TIDE))).any(1).mean()
        distinct_false = len(set(mem[(mem >= 0) & (mem % R == TIDE) & (mem != pair(MOON, TIDE))].tolist()))
        out.append(dict(true=float(true_), tide_any=float(tide_any), tide_false=float(tide_false), distinct_false=distinct_false))
    return out


def relight(sim, cap=CAP, result=TIDE):
    """Test every TEST_EVERY days from the day the need returns. Returns per-instance years to first pass
    (np.nan if censored) and the passer's Swapped and Storm results."""
    AW = sim.AW
    T = np.full(AW, np.nan)
    swap_m = np.full(AW, np.nan); swap_d = np.full(AW, np.nan); storm = np.full(AW, np.nan)
    t_start = sim.t
    while True:
        open_ = np.where(np.isnan(T))[0]
        if not len(open_) or sim.t - t_start > cap * 365:
            break
        fp = p17.first_pass(sim, open_, result)
        hit = open_[fp >= 0]
        if len(hit):
            T[hit] = (sim.t - t_start) / 365.0
            who = fp[fp >= 0]
            om, od = p17.swapped_scores(sim, hit, result)
            swap_m[hit] = om[np.arange(len(hit)), who]
            swap_d[hit] = od[np.arange(len(hit)), who]
            if result == TIDE:
                st = p17.storm_scores(sim, hit)
                storm[hit] = st[np.arange(len(hit)), who]
        for _ in range(TEST_EVERY):
            sim.step()
    return T, swap_m, swap_d, storm


def job_A(args):
    K, cult, batch, extra, tag = args
    seed = 1000 * K + 100 * int(cult) + batch + 17 * (sum(map(ord, tag)) % 1000)
    t0 = time.time()
    sim = Sim(W=W_A, seed=seed, arms=(0, 1, 2, 3, 4), K=K, cult=cult, **extra)
    # burn-in with tide need: record first discovery year per instance
    Tburn, *_ = relight(sim, cap=BURN)
    # relight() overshoots to the next test day; bring every batch to exactly BURN years
    while sim.t < BURN * 365:
        sim.step()
    burn_pass_end = p17.first_pass(sim, np.arange(sim.AW)) >= 0
    breaks = BREAKS if tag == 'main' else (100,)
    rows = []
    for L in breaks:
        f = copy.deepcopy(sim)
        f.rng = np.random.default_rng(seed * 7 + L)
        f.snapshot_rule()
        f.need[:, TIDE] = False
        run_days(f, L)
        f.need[:, TIDE] = True
        ss = story_stats(f)
        f.restore_rule()
        T, sm, sd, st = relight(f)
        for i in range(f.AW):
            a = int(f.arm[i]); w = int(f.world[i])
            row = dict(tag=tag, K=K, cult=bool(cult), batch=batch, L=L, arm=p17.ARM_NAMES[a], world=w,
                       T=None if np.isnan(T[i]) else float(T[i]),
                       burn_T=None if np.isnan(Tburn[i]) else float(Tburn[i]), burn_end=bool(burn_pass_end[i]),
                       swap_moon=None if np.isnan(sm[i]) else float(sm[i]),
                       swap_decoy=None if np.isnan(sd[i]) else float(sd[i]),
                       storm=None if np.isnan(st[i]) else float(st[i]))
            row.update({'st_' + k: v for k, v in ss[w].items()})
            rows.append(row)
    out = os.path.join(RAW, 'A_%s_K%d_c%d_b%d.json' % (tag, K, int(cult), batch))
    json.dump(dict(rows=rows, secs=time.time() - t0, params=sim.p), open(out, 'w'))
    return out, time.time() - t0


def job_B(args):
    K, gamma, twin, cond, batch = args
    seed = 50000 + 1000 * K + 100 * int(gamma) + 10 * int(twin) + batch
    t0 = time.time()
    sim = Sim(W=40, seed=seed, arms=(0, 1), K=K, gamma=gamma, twin=twin)
    AW = sim.AW
    rows = []
    if cond == 'naive':
        sim.need[:, TIDE] = False
        sim.need[:, NIGHT] = True
        T, sm, sd, _ = relight(sim, cap=CAP, result=NIGHT)
        Ttide = np.full(AW, np.nan)
    else:
        # shore first; switch night on in each world when its shore problem is first solved
        Ttide = np.full(AW, np.nan)
        T = np.full(AW, np.nan); sm = np.full(AW, np.nan); sd = np.full(AW, np.nan)
        night_start = np.full(AW, -1)
        while sim.t <= 2 * CAP * 365:
            o1 = np.where(np.isnan(Ttide) & (sim.t <= CAP * 365))[0]
            if len(o1):
                fp = p17.first_pass(sim, o1, TIDE)
                hit = o1[fp >= 0]
                Ttide[hit] = sim.t / 365.0
                sim.need[hit, NIGHT] = True
                night_start[hit] = sim.t
            o2 = np.where((night_start >= 0) & np.isnan(T) & (sim.t - night_start <= CAP * 365))[0]
            if len(o2):
                fp = p17.first_pass(sim, o2, NIGHT)
                hit = o2[fp >= 0]
                if len(hit):
                    T[hit] = (sim.t - night_start[hit]) / 365.0
                    who = fp[fp >= 0]
                    om, od = p17.swapped_scores(sim, hit, NIGHT, decoy=p17.TWIN_SIGN if not twin else MOON)
                    sm[hit] = om[np.arange(len(hit)), who]; sd[hit] = od[np.arange(len(hit)), who]
            pending = (np.isnan(Ttide) & (sim.t <= CAP * 365)) | ((night_start >= 0) & np.isnan(T) & (sim.t - night_start <= CAP * 365))
            if not pending.any():
                break
            for _ in range(TEST_EVERY):
                sim.step()
    for i in range(AW):
        rows.append(dict(K=K, gamma=gamma, twin=bool(twin), cond=cond, batch=batch, arm=p17.ARM_NAMES[int(sim.arm[i])],
                         world=int(sim.world[i]), T=None if np.isnan(T[i]) else float(T[i]),
                         T_tide=None if np.isnan(Ttide[i]) else float(Ttide[i])))
    out = os.path.join(RAW, 'B_K%d_g%g_t%d_%s_b%d.json' % (K, gamma, int(twin), cond, batch))
    json.dump(dict(rows=rows, secs=time.time() - t0), open(out, 'w'))
    return out, time.time() - t0


def job_calib(args):
    eps, = args
    sim = Sim(W=24, seed=777, arms=(0,), K=4, eps=eps)
    T, *_ = relight(sim, cap=BURN)
    return dict(eps=eps, solved=float(np.mean(~np.isnan(T))), T=[None if np.isnan(x) else float(x) for x in T])


def _call(fa):
    f, a = fa
    try:
        return f(a)
    except Exception as e:  # keep the pool alive; report the failure
        import traceback
        return 'FAILED %r: %s' % (a, traceback.format_exc()), 0


if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'calib':
        eps = float(sys.argv[2]) if len(sys.argv) > 2 else p17.DEFAULTS['eps']
        r = job_calib((eps,))
        json.dump(r, open(os.path.join(RAW, 'calib_eps%g.json' % eps), 'w'))
        print('eps', eps, 'share of worlds solved within %d years: %.2f' % (BURN, r['solved']))
        sys.exit()
    if what == 'A':
        jobs = [(K, c, b, {}, 'main') for K in sorted(KS, reverse=True) for c in (False, True) for b in range(BATCHES_A)]
        fn = job_A
    elif what == 'sens':
        jobs = [(4, False, b, dict(p_low=0.3), 'plow0.3') for b in range(BATCHES_A)] + \
               [(4, False, b, dict(f_year=0.03), 'forget0.03') for b in range(BATCHES_A)] + \
               [(4, False, b, dict(q_story=0.2), 'qstory0.2') for b in range(BATCHES_A)]
        fn = job_A
    elif what == 'big':
        jobs = [(K, c, b, dict(nsign=80), 'pairs400') for K in (16, 4, 1) for c in (False, True) for b in range(BATCHES_A)]
        fn = job_A
    elif what == 'B':
        jobs = [(K, g, tw, cond, 0) for (K, g) in [(4, 2.0), (2, 2.0), (8, 2.0), (4, 0.0)] for tw in (False, True) for cond in ('after', 'naive')]
        fn = job_B
    if what == 'all':
        jobs = [(job_A, (K, c, b, {}, 'main')) for K in sorted(KS, reverse=True) for c in (False, True) for b in range(BATCHES_A)]
        jobs += [(job_A, (K, c, b, dict(nsign=80), 'pairs400')) for K in (16, 4, 1) for c in (False, True) for b in range(BATCHES_A)]
        jobs += [(job_B, (K, g, tw, cond, 0)) for (K, g) in [(4, 2.0), (2, 2.0), (8, 2.0), (4, 0.0)] for tw in (False, True) for cond in ('after', 'naive')]
        jobs += [(job_A, a) for a in [(4, False, b, dict(p_low=0.3), 'plow0.3') for b in range(BATCHES_A)] +
                 [(4, False, b, dict(f_year=0.03), 'forget0.03') for b in range(BATCHES_A)] +
                 [(4, False, b, dict(q_story=0.2), 'qstory0.2') for b in range(BATCHES_A)]]
    else:
        jobs = [(fn, a) for a in jobs]
    procs = int(os.environ.get('P17_PROCS', '4'))
    with Pool(procs) as pool:
        for out, secs in pool.imap_unordered(_call, jobs):
            print(out, round(secs), flush=True)
