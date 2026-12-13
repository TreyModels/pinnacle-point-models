"""E2 baseline check (results/RESULTS_e2_baseline.md). Usage: python run_e2_baseline.py <out.jsonl> <workers> [n_seeds]

Cell: 10 bands, contact x0.25, no story (arm none), N_D = 200, sigma 0.3, 3,000 years, last 1,000 scored.
Arms:
  p19    no clock, sched=None: the P19 meeting rule (cult.py code path). Reproduces results/p19_thresh.jsonl seed by seed.
  none   E2 no-clock arm (chance meetings through the clock layer), s_buf = 0
  local, moon  as in E2, main error level, s_buf = 0
The mortality buffer is switched off here because P19 has none. Seeds are paired across arms.
"""
import sys, os, json, multiprocessing as mp
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clock, cult_clock

TS = [60, 120, 240, 480]          # separations asked for in the brief; the E2 grid also had 15, 30, 960, 1920
TS_ALL = [15, 30, 60, 120, 240, 480, 960, 1920]
QM, DM, ND, Y = 0.002, 0.001, 200, 3000

def key(s): return '|'.join('%s=%s' % (k, s[k]) for k in sorted(s))

def job(s):
    s = dict(s); s.pop('_k', None)
    kw = dict(arm='none', seed=s['seed'], n_d=ND, B=10, contact_mult=0.25, sigma=0.3, Y=Y)
    if s['regime'] == 'p19':
        o = cult_clock.World(**kw).run(); cm = {}
    else:
        sc = clock.simulate(s['regime'], s['T'], s['d'], s['q'], s['seed'], Y=Y)
        cm = clock.metrics(sc, slice(Y - 1000, Y))
        o = cult_clock.World(sched=sc, s_buf=0.0, **kw).run()
    keep = {k: o[k] for k in ('held90', 'held_frac', 'bandfc', 'surv40')}
    return dict(s, **cm, **keep)

def specs(n):
    out = []
    for seed in range(1, n + 1):
        out.append(dict(regime='p19', T=0, d=0.0, q=0.0, seed=seed))
        for T in TS_ALL:
            out.append(dict(regime='none', T=T, d=0.0, q=0.0, seed=seed))
            out.append(dict(regime='local', T=T, d=DM, q=QM, seed=seed))
            out.append(dict(regime='moon', T=T, d=0.0, q=QM, seed=seed))
    return out

if __name__ == '__main__':
    fn, nw = sys.argv[1], int(sys.argv[2]); n = int(sys.argv[3]) if len(sys.argv) > 3 else 100
    sp = [dict(s, _k=key(s)) for s in specs(n)]
    done = set()
    if os.path.exists(fn):
        for l in open(fn):
            try: done.add(json.loads(l)['_k'])
            except Exception: pass
    todo = [s for s in sp if s['_k'] not in done]
    print('total', len(sp), 'todo', len(todo), flush=True)
    todo.sort(key=lambda s: (s['seed'], s['T']))
    with mp.Pool(nw) as pool, open(fn, 'a') as f:
        for i, r in enumerate(pool.imap(job, todo, chunksize=1)):
            f.write(json.dumps(r) + '\n'); f.flush()
