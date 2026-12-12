"""E2 runner. python run_e2.py <stage A|B|C> <out.jsonl> <workers>. Resumable: skips keys already in the output."""
import sys, os, json, itertools, multiprocessing as mp
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clock, cult_clock

TS = [15, 30, 60, 120, 240, 480, 960, 1920]
QS = [0.0005, 0.002, 0.008]; DS = [0.0002, 0.001, 0.004]
QM, DM = 0.002, 0.001
ND = 200; Y = 3000

def key(s):
    return '|'.join('%s=%s' % (k, s[k]) for k in sorted(s))

def job(s):
    s = dict(s)
    if s['stage'] == 'A':
        sc = clock.simulate(s['regime'], s['T'], s['d'], s['q'], s['seed'], Y=600)
        return dict(s, **clock.metrics(sc))
    sc = clock.simulate(s['regime'], s['T'], s['d'], s['q'], s['seed'], Y=Y)
    cm = clock.metrics(sc, slice(Y - 1000, Y))
    w = cult_clock.World(arm=s['arm'], seed=s['seed'], n_d=ND, B=10, contact_mult=0.25, sigma=0.3, Y=Y, sched=sc, s_buf=s['s_buf'])
    o = w.run()
    keep = {k: o[k] for k in ('held90', 'held_frac', 'bandfc', 'bandfc_coast', 'md_mean', 'surv40', 'false_by', 'wrong_lock')}
    return dict(s, **cm, **keep)

def specs(stage):
    out = []
    if stage == 'A':
        for seed in range(1, 21):
            for T in TS:
                out.append(dict(stage='A', regime='none', T=T, d=0.0, q=0.0, seed=seed))
                out.append(dict(stage='A', regime='perfect', T=T, d=0.0, q=0.0, seed=seed))
                for q, d in itertools.product(QS, DS):
                    for r in ('local', 'moon'):
                        out.append(dict(stage='A', regime=r, T=T, d=d, q=q, seed=seed))
    elif stage == 'B':
        for seed in range(1, 25):
            for T in TS:
                for arm in ('none', 'tide'):
                    for r in ('none', 'local', 'moon') + (('perfect',) if arm == 'none' else ()):
                        out.append(dict(stage='B', arm=arm, regime=r, T=T, d=DM if r == 'local' else 0.0, q=QM if r in ('local', 'moon') else 0.0, s_buf=0.3, seed=seed))
    else:
        for seed in range(1, 13):
            for T in (60, 240, 960):
                for (q, d) in ((QS[0], DS[0]), (QS[2], DS[2]), (QS[0], DS[2]), (QS[2], DS[0])):
                    for r in ('local', 'moon'):
                        out.append(dict(stage='C', arm='none', regime=r, T=T, d=d if r == 'local' else 0.0, q=q, s_buf=0.3, seed=seed))
        for seed in range(1, 25):
            for T in (60, 240, 960):
                for r in ('none', 'local', 'moon'):
                    out.append(dict(stage='C0', arm='none', regime=r, T=T, d=DM if r == 'local' else 0.0, q=QM if r != 'none' else 0.0, s_buf=0.0, seed=seed))
    return out

if __name__ == '__main__':
    stage, fn, nw = sys.argv[1], sys.argv[2], int(sys.argv[3])
    sp = specs(stage)
    done = set()
    if os.path.exists(fn):
        for l in open(fn):
            try: done.add(json.loads(l)['_k'])
            except Exception: pass
    sp = [dict(s, _k=key(s)) for s in sp]
    todo = [s for s in sp if s['_k'] not in done]
    print('stage', stage, 'total', len(sp), 'todo', len(todo), flush=True)
    todo.sort(key=lambda s: (s['seed'], s['T']))     # whole seeds first: partial runs stay paired
    with mp.Pool(nw) as pool, open(fn, 'a') as f:
        for i, r in enumerate(pool.imap(job, todo, chunksize=1)):
            f.write(json.dumps(r) + '\n'); f.flush()
            if i % 100 == 0: print(i, len(todo), flush=True)
