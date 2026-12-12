"""E3 driver. Usage: python mc_e3.py OUT.jsonl NPROC [WORLDS] [SENS_WORLDS]. Resumable: finished tasks are skipped."""
import sys, os, json, time, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e3

MS = (1, 1.5, 2, 3, 4, 5, 6, 8, 10, 15, 30, 100, 300, 1000)
KS = tuple(range(1, 9))
FS = (0.0, 1.0, 4.0)
SENS = {'V4': dict(V=4), 'V6': dict(V=6), 'W2': dict(W=2.0), 'W10': dict(W=10.0), 'A6': dict(A=6.0), 'A24': dict(A=24.0)}


def tasks(nw, ns):
    T = []
    for s in range(1, nw + 1):                      # seed by seed so a cut-off run stays balanced
        for f in FS:
            for k in KS:
                T.append(dict(tag='main', arm='solo', k=k, m=1.0, f=f, seed=s))
                T.append(dict(tag='main', arm='observe', k=k, m=1.2, f=f, seed=s))
                for m in MS:
                    T.append(dict(tag='main', arm='teach', k=k, m=float(m), f=f, seed=s))
        if s <= ns:
            for name, kw in SENS.items():
                for k in range(3, 8):
                    T.append(dict(tag=name, arm='solo', k=k, m=1.0, f=1.0, seed=s, **kw))
                    for m in MS:
                        T.append(dict(tag=name, arm='teach', k=k, m=float(m), f=1.0, seed=s, **kw))
    return T


def key(t): return json.dumps(t, sort_keys=True)


def one(t):
    kw = {a: b for a, b in t.items() if a != 'tag'}
    return dict(t=t, r=e3.run(**kw))


if __name__ == '__main__':
    out, nproc = sys.argv[1], int(sys.argv[2])
    nw = int(sys.argv[3]) if len(sys.argv) > 3 else 100
    ns = int(sys.argv[4]) if len(sys.argv) > 4 else 50
    done = set()
    if os.path.exists(out):
        for l in open(out):
            try: done.add(key(json.loads(l)['t']))
            except Exception: pass
    todo = [t for t in tasks(nw, ns) if key(t) not in done]
    print('todo', len(todo), 'done', len(done), flush=True)
    t0 = time.time()
    with open(out, 'a') as fh, mp.Pool(nproc) as pool:
        for i, o in enumerate(pool.imap(one, todo, chunksize=20)):
            fh.write(json.dumps(o) + '\n')
            if i % 500 == 0: fh.flush(); print(i, round(time.time() - t0), flush=True)
    print('FINISHED', round(time.time() - t0), flush=True)
