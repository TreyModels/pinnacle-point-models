"""Driver. Usage: python mc_rc.py OUT.jsonl NPROC. Resumable: finished tasks are skipped."""
import sys, os, json, time, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rc


def tasks():
    T = []
    for sd in range(1, 31):
        for m in (1.0, 2.0, 3.3):
            for s in (0.0, 0.4):
                for inv in (1.0, 3.0):
                    for sh in (0.0, 0.01, 0.03):
                        base = dict(m=m, s=s, inv=inv, shock_rate=sh, seed=sd)
                        for c in (0.1, 0.4, 0.9): T.append(dict(regime='river', c_riv=c, **base))
                        for cl in (0.05, 0.3):
                            for gf in (0.1, 0.5, 2.0):
                                for G in (3, 10): T.append(dict(regime='coast', c_low=cl, g_freq=gf, G=G, **base))
    return T


def key(t): return json.dumps(t, sort_keys=True)


def one(t): return dict(t=t, r=rc.run(**t))


if __name__ == '__main__':
    out, nproc = sys.argv[1], int(sys.argv[2])
    done = set()
    if os.path.exists(out):
        for l in open(out):
            try: done.add(key(json.loads(l)['t']))
            except Exception: pass
    todo = [t for t in tasks() if key(t) not in done]
    print('todo', len(todo), 'done', len(done), flush=True)
    t0 = time.time()
    with open(out, 'a') as fh, mp.Pool(nproc) as pool:
        for i, o in enumerate(pool.imap(one, todo, chunksize=10)):
            fh.write(json.dumps(o) + '\n')
            if i % 300 == 0: fh.flush(); print(i, round(time.time() - t0), flush=True)
    print('FINISHED', round(time.time() - t0), flush=True)
