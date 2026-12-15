"""E3b driver. Usage: python mc_e3b.py OUT.jsonl NPROC [WORLDS] [CASCADE_WORLDS]. Resumable: finished tasks are skipped.
Run from any directory; paths are relative to this file."""
import sys, os, json, time, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e3b

MS = (1, 1.5, 2, 2.5, 3, 3.3, 4, 5, 6, 8, 10, 15, 30, 100)
KB = (4, 5, 6, 8)
NO = (0, 1, 2, 3)
BC = (0.0, 0.25, 0.5, 1.0, 2.0, 5.0, 10.0)
BC_F = (0.0, 1.0, 2.0)


def tasks(nw, ncas):
    T = []
    for s in range(1, ncas + 1):
        for kb in (5, 6):
            for b in (0.0, 0.5, 2.0):
                for m in (1.0, 2.0, 3.0):
                    for drop in (None, 'net', 'snare', 'spear'):
                        T.append(dict(tag='cascade', kb=kb, n=3, b=b, m=m, f=1.0, seed=s, drop=drop))
                    T.append(dict(tag='order', kb=kb, n=3, b=b, m=m, f=1.0, seed=s))
    for s in range(1, nw + 1):                      # seed by seed so a cut-off run stays balanced
        for kb in KB:
            for n in NO:
                for b in BC:
                    for m in MS:
                        T.append(dict(tag='main', kb=kb, n=n, b=b, m=float(m), f=1.0, seed=s))
    for s in range(1, nw + 1):
        for f in (0.0, 4.0):
            for kb in KB:
                for n in NO:
                    for b in BC_F:
                        for m in MS:
                            T.append(dict(tag='fsens', kb=kb, n=n, b=b, m=float(m), f=f, seed=s))
    return T


def key(t): return json.dumps(t, sort_keys=True)


def one(t):
    net = e3b.make_network(t['kb'], t['n'], t['b'])
    kw = dict(arm='teach', m=t['m'], f=t['f'], seed=t['seed'], net=net)
    tag = t['tag']
    if tag in ('main', 'fsens'): kw['early_stop'] = True
    if tag == 'cascade': kw.update(drop=t['drop'], drop_year=300)
    if tag == 'order': kw.update(start='empty')
    r = e3b.run(**kw)
    if tag in ('main', 'fsens'):
        return dict(t=t, r=dict(p=int(r['persist']), s=round(r['share_late'], 4)))
    pr = r['prod']
    return dict(t=t, r=dict(p=int(r['persist']), s=round(r['share_late'], 4),
                            o={k: [int(v['persist']), round(v['share_late'], 4), v['first_any'], v['first_half']] for k, v in pr.items()}))


if __name__ == '__main__':
    out, nproc = sys.argv[1], int(sys.argv[2])
    nw = int(sys.argv[3]) if len(sys.argv) > 3 else 60
    ncas = int(sys.argv[4]) if len(sys.argv) > 4 else 100
    done = set()
    if os.path.exists(out):
        for l in open(out):
            try: done.add(key(json.loads(l)['t']))
            except Exception: pass
    todo = [t for t in tasks(nw, ncas) if key(t) not in done]
    print('todo', len(todo), 'done', len(done), flush=True)
    t0 = time.time()
    with open(out, 'a') as fh, mp.Pool(nproc) as pool:
        for i, o in enumerate(pool.imap(one, todo, chunksize=20)):
            fh.write(json.dumps(o) + '\n')
            if i % 1000 == 0: fh.flush(); print(i, round(time.time() - t0), flush=True)
    print('FINISHED', round(time.time() - t0), flush=True)
