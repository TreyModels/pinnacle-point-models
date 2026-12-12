"""Runner for P19 (see docs/prereg/p19_cult_network.md). Usage: python run_p19.py calib|main|thresh|robust"""
import sys, os, json, itertools, multiprocessing as mp, numpy as np
import cult

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'results')
CAL = os.path.join(OUT, 'p19_calib.json')

def calib_one(a):
    nd, seed = a
    w = cult.World(arm='none', seed=seed, n_d=nd, B=1, coast_share=1.0, mig=0, visit=0)
    w.run(); return dict(n_d=nd, seed=seed, held_all=float(np.mean(w.log['net'])))

def job(spec):
    s = dict(spec); tag = s.pop('tag')
    arm = s['arm']
    if arm in ('contact', 'empty'):
        s['replay_of'] = {}
    if arm == 'tide_nomarks':
        s['arm'] = 'tide'; s['marks'] = False
    if arm == 'empty_endog':
        s['arm'] = 'empty'
    out = cult.run_cell(s)
    return dict(tag=tag, **{k: v for k, v in spec.items() if k != 'tag'}, **out)

def nd():
    return json.load(open(CAL))['n_d']

def run_jobs(specs, fn):
    with mp.Pool(4) as pool, open(fn, 'w') as f:
        for i, r in enumerate(pool.imap_unordered(job, specs, chunksize=1)):
            f.write(json.dumps(r) + '\n'); f.flush()
            if i % 200 == 0: print(i, len(specs), flush=True)

if __name__ == '__main__':
    phase = sys.argv[1]
    if phase == 'calib':
        vals = [50, 100, 200, 400, 800, 1600, 3200]
        with mp.Pool(4) as pool:
            res = pool.map(calib_one, [(v, s) for v in vals for s in range(1, 21)])
        tab = {v: float(np.mean([r['held_all'] for r in res if r['n_d'] == v])) for v in vals}
        ok = [v for v in vals if tab[v] <= 0.30]
        json.dump(dict(table=tab, n_d=ok[0] if ok else 3200, met=bool(ok)), open(CAL, 'w'), indent=1)
        print(tab, ok[:1])
    elif phase == 'main':
        N = nd(); specs = []
        for sig in (0.1, 0.3, 0.6):
            for seed in range(1, 61):
                specs.append(dict(tag='main', arm='none', sigma=sig, secret=False, must=True, seed=seed, n_d=N))
            for secret, must in itertools.product((False, True), (True, False)):
                for arm in ('tide', 'contact', 'empty', 'empty_endog', 'tide_nomarks'):
                    for seed in range(1, 61):
                        specs.append(dict(tag='main', arm=arm, sigma=sig, secret=secret, must=must, seed=seed, n_d=N))
        run_jobs(specs, os.path.join(OUT, 'p19_main.jsonl'))
    elif phase == 'thresh':
        N = nd(); specs = []
        for B in (10, 20, 40, 80):
            for cm in (0.25, 1.0, 4.0):
                for arm in ('none', 'tide', 'contact'):
                    for seed in range(1, 41):
                        specs.append(dict(tag='thresh', arm=arm, B=B, contact_mult=cm, sigma=0.3, secret=False, must=True, seed=seed, n_d=N))
        specs.sort(key=lambda s: -s['B'])
        run_jobs(specs, os.path.join(OUT, 'p19_thresh.jsonl'))
    elif phase == 'robust':
        N = nd(); specs = []
        for mult in (0.25, 4):
            for arm in ('none', 'contact', 'empty', 'tide'):
                for seed in range(1, 41):
                    specs.append(dict(tag='robust', arm=arm, sigma=0.3, secret=False, must=True, seed=seed, n_d=int(round(N * mult)), nd_mult=mult))
        run_jobs(specs, os.path.join(OUT, 'p19_robust.jsonl'))
