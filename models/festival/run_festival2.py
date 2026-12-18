"""Run the Festival v2 grid. Resumable: skips (cell, seed) pairs already in the output file.
Usage: nice -n 10 python run_festival2.py OUT.jsonl [workers]"""
import os, sys, json, itertools
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('VECLIB_MAXIMUM_THREADS', '1')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import festival2
from multiprocessing import Pool

SEEDS_MAIN, SEEDS_SENS = 60, 40
S_LIST = [0.34, 0.5, 0.75, 0.9]
RULES, MODES = ['child', 'best'], ['person', 'object']


def cells():
    out = []
    for s, r, m, fe in itertools.product(S_LIST, RULES, MODES, [True, False]):
        out.append((f'main|s{s}|{r}|{m}|fest{int(fe)}', dict(s=s, rule=r, mode=m, festival=fe), SEEDS_MAIN))
    for s in S_LIST:
        out.append((f'cap1|s{s}', dict(s=s, cap=1, start=1), SEEDS_MAIN))
        out.append((f'cap2|s{s}', dict(s=s, cap=2, start=2), SEEDS_MAIN))
    for r, m, fe in itertools.product(RULES, MODES, [True, False]):
        out.append((f'emerge|s0.75|{r}|{m}|fest{int(fe)}', dict(s=0.75, rule=r, mode=m, festival=fe, start=1), SEEDS_MAIN))
    sens = {'q0.003': dict(q=0.003), 'q0.03': dict(q=0.03), 'sig6': dict(sig_s=6.0), 'sig20': dict(sig_s=20.0),
            'walk0.5': dict(walk=0.5), 'walk2': dict(walk=2.0), 'h0.5': dict(h_inh=0.5), 'h0.95': dict(h_inh=0.95),
            'tau0.1': dict(tau_f=0.1), 'tau0.5': dict(tau_f=0.5), 'K2': dict(K=2), 'K8': dict(K=8),
            'sudden0': dict(sudden=0.0), 'sudden0.5': dict(sudden=0.5)}
    for name, kw in sens.items():
        for rule, mode in [('child', 'person'), ('best', 'object')]:
            out.append((f'sens|{name}|{rule}|{mode}|cap3', dict(kw, rule=rule, mode=mode), SEEDS_SENS))
        out.append((f'sens|{name}|cap1', dict(kw, cap=1, start=1), SEEDS_SENS))
    return out


def work(job):
    cell, kw, seed = job
    r = festival2.run(seed, **kw)
    r['cell'] = cell; r['seed'] = seed
    return r


if __name__ == '__main__':
    path = sys.argv[1]; workers = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    done = set()
    if os.path.exists(path):
        for line in open(path):
            try:
                d = json.loads(line); done.add((d['cell'], d['seed']))
            except Exception:
                pass
    jobs = [(c, kw, s) for c, kw, n in cells() for s in range(n) if (c, s) not in done]
    print(f'{len(jobs)} jobs to run, {len(done)} done', flush=True)
    os.nice(10)
    with Pool(workers, initializer=lambda: os.nice(0)) as pool, open(path, 'a') as f:
        for i, r in enumerate(pool.imap_unordered(work, jobs, chunksize=4)):
            f.write(json.dumps(r) + '\n'); f.flush()
            if i % 200 == 0: print(i, flush=True)
    print('done', flush=True)
