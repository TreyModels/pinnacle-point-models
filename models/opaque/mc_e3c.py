"""E3c driver. Usage: python mc_e3c.py OUT.jsonl NPROC. Resumable: finished tasks are skipped."""
import sys, os, json, time, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e3c

MS = (1, 1.5, 2, 2.5, 3, 3.5, 4, 5)
SS = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.65, 0.8, 1.0)
BASE = dict(ratchet=True, years=2000, f=1.0)
SENS = {'V4': dict(V=4), 'V6': dict(V=6), 'W2': dict(W=2.0), 'W10': dict(W=10.0), 'g0': dict(g=0.0), 'g05': dict(g=0.5),
        'r0005': dict(r_inn=0.0005), 'r008': dict(r_inn=0.008), 'f0': dict(f=0.0), 'f4': dict(f=4.0), 'A6': dict(A=6.0),
        'nofall': dict(fallback=False), 'ladder': dict(ladder=True)}
SHOCKS = {'crash50': dict(shock='crash', crash=0.5), 'crash80': dict(shock='crash', crash=0.8),
          'crash90': dict(shock='crash', crash=0.9), 'wipe': dict(shock='wipe'), 'both': dict(shock='both', crash=0.8)}


def tasks():
    T = []
    for sd in range(1, 61):
        for m in MS:
            for s in SS:
                T.append(dict(tag='main', m=float(m), s=s, seed=sd))
    for sd in range(1, 41):
        for m in (2.0, 3.0):
            for s in (0.3, 0.5, 0.8):
                for d in (0.0, 0.02, 0.2, 0.5, 1.0):
                    T.append(dict(tag='decay%g' % d, m=m, s=s, seed=sd, decay=d))
                for nz in (0.1, 0.25, 0.5):
                    T.append(dict(tag='noise%g' % nz, m=m, s=s, seed=sd, noise=nz))
            for s in (0.0, 0.3, 0.5, 0.8):
                for name, kw in SHOCKS.items():
                    T.append(dict(tag=name, m=m, s=s, seed=sd, **kw))
            for s in (0.0, 0.5):
                for name, kw in SENS.items():
                    T.append(dict(tag='sens_' + name, m=m, s=s, seed=sd, **kw))
    for sd in range(1, 61):   # post hoc fine grid for the break-even (added after the main run)
        for m in (2.0, 3.0, 3.3):
            for s in (0.32, 0.34, 0.36, 0.38):
                T.append(dict(tag='fine', m=m, s=s, seed=sd))
    return T


def key(t): return json.dumps(t, sort_keys=True)


def one(t):
    kw = {a: b for a, b in t.items() if a != 'tag'}
    return dict(t=t, r=e3c.run(**{**BASE, **kw}))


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
