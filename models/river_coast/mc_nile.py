"""Run 2 driver (Nile model + coast_var). Usage: python mc_nile.py OUT.jsonl NPROC. Resumable."""
import sys, os, json, time, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rc, timing

NILE = timing.nile(); COAST = timing.coast()


def tasks():
    T = []
    for sd in range(1, 21):
        for fs in (0.3, 0.5):
            for m in (1.0, 2.0, 3.3):
                for s in (0.0, 0.4):
                    for inv in (1.0, 3.0):
                        base = dict(m=m, s=s, inv=inv, seed=sd, flood_sd=fs)
                        for cue in ('river', 'star', 'moon', 'none'):
                            e, c = NILE[cue]
                            for cr in (0.1, 0.4, 0.9):
                                for cp in (0.0, 1.0):
                                    T.append(dict(regime='river', arm='nile', cue=cue, c_riv=cr, c_pulse=cp, eff=round(e, 4), cue_cost=c, flood_corr=0.9, **base))
                        e, c = COAST['moon']
                        for cl in (0.05, 0.3):
                            for gf in (0.1, 0.5, 2.0):
                                for G in (3, 10):
                                    T.append(dict(regime='coast', arm='coast_var', cue='moon', c_low=cl, g_freq=gf, G=G, eff=round(e, 4), cue_cost=c, flood_corr=0.1, **base))
    return T


def key(t): return json.dumps(t, sort_keys=True)


def one(t):
    kw = {a: b for a, b in t.items() if a not in ('arm', 'cue')}
    return dict(t=t, r=rc.run(**kw))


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
