"""P21 driver: runs the pre-registered grid and appends one JSON line per finished world (flushed).
Usage: python mc_p21.py OUT.jsonl NPROC [SEEDS] [LONG_SEEDS]
Resume: tasks already in OUT.jsonl (same task dict) are skipped.
Order: main grid seed by seed (a cut-off run stays paired across arms and cells); the long dig runs are slotted in
after seed 10 so that they finish even if the main grid is cut short."""
import sys, os, json, time, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p21

LS = (1, 3, 7, 14)
MS = (64, 1024, 16384)
GS = (0.0, 1.0, 3.0)
SLOTS = ('priced', 'fixed')


def tasks(seeds, long_seeds):
    T = []
    for s in range(1, seeds + 1):
        for L in LS:
            for M in MS:
                for G in GS:
                    for sl in SLOTS:
                        for arm in p21.ARMS:
                            T.append(dict(kind='break', arm=arm, slots=sl, L=L, M=M, G_meet=G, seed=s))
        if s == 10:
            for ls in range(1, 11):              # sensitivity: every search follows a story or mark if one exists
                for M in MS:
                    for sl in SLOTS:
                        for arm in ('baseline', 'lore', 'trace', 'decoy', 'place'):
                            T.append(dict(kind='qpoint1', arm=arm, slots=sl, L=3, M=M, G_meet=1.0, q_point=1.0, seed=ls))
            for ls in range(1, long_seeds + 1):
                for sl in SLOTS:
                    for arm in p21.ARMS:
                        T.append(dict(kind='long', arm=arm, slots=sl, L=3, M=1024, G_meet=1.0, seed=ls))
    return T


def rle(x):
    x = list(map(int, x)); out = []; cur = x[0]; k = 0
    for v in x:
        if v == cur: k += 1
        else: out.append([cur, k]); cur = v; k = 1
    out.append([cur, k]); return out


def one(t):
    t0 = time.time(); kw = {k: v for k, v in t.items() if k != 'kind'}
    try:
        if t['kind'] in ('break', 'qpoint1'):
            o = p21.run(**kw); r = p21.summarize(o)
        else:
            o = p21.run(sched='long', **kw)
            r = dict(need=rle(o['need']), prac=rle(o['prac']), works=o['works'],
                     prac_share_on=float(o['prac'][o['need'] == 1].mean()))
    except Exception as e:
        import traceback
        return dict(task=t, error=repr(e), tb=traceback.format_exc())
    r['task'] = t; r['secs'] = round(time.time() - t0, 1)
    return r


if __name__ == '__main__':
    out = sys.argv[1]; npr = int(sys.argv[2])
    seeds = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    long_seeds = int(sys.argv[4]) if len(sys.argv) > 4 else 10
    done = set()
    if os.path.exists(out):
        for line in open(out):
            try:
                d = json.loads(line)
                if 'error' not in d: done.add(json.dumps(d['task'], sort_keys=True))
            except Exception: pass
    T = [t for t in tasks(seeds, long_seeds) if json.dumps(t, sort_keys=True) not in done]
    if os.environ.get('KIND'): T = [t for t in T if t['kind'] == os.environ['KIND']]
    if os.environ.get('LIMIT'): T = T[:int(os.environ['LIMIT'])]
    print('tasks', len(T), 'already', len(done), time.strftime('%H:%M:%S'), flush=True)
    with mp.Pool(npr) as pool, open(out, 'a') as f:
        for k, o in enumerate(pool.imap_unordered(one, T, chunksize=1)):
            f.write(json.dumps(o) + '\n'); f.flush()
            if k % 200 == 0: print(k, time.strftime('%H:%M:%S'), flush=True)
    print('done', time.strftime('%H:%M:%S'), flush=True)
