"""P16 stage 1: one medium per world. Writes results/p16_stage1.json (one row per world). At most 4 processes."""
import json, os, sys, time, multiprocessing as mp
import medium as md, medium_tide as mt
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'results', 'p16_stage1.json')
RUNGS = ['0', '1', '2', '3', '4']; WALK = (0.0, 0.5, 1.0); RET = (1.5, 3.0, 4.5)

def jobs(S, Y):
    J = []
    for sd in range(1, S + 1):
        for d in WALK:
            for s in RET:
                if md.run('0', d, s, Y=1)['needed']: J += [('main', r, d, s, sd, Y, {}) for r in RUNGS]
        for s in (3.0, 4.5):
            J += [('rival', r, 1.0, s, sd, Y, {}) for r in ('1s', '2t', '3b')]
            for k, v in (('eye', 0.5), ('eye', 2.0), ('own', 0.03), ('own', 0.3)): J += [('sens', r, 1.0, s, sd, Y, {k: v}) for r in RUNGS]
        for tol in (0.1, 0.3, 0.6): J += [('herd', r, 1.0, 3.0, sd, Y, dict(skill='herd', tol=tol)) for r in RUNGS]
    return J

def one(j):
    tag, r, d, s, sd, Y, kw = j; t = time.time(); o = md.run(r, d, s, seed=sd, Y=Y, **kw)
    return dict(tag=tag, rung=r, d=d, s=s, seed=sd, Y=Y, set=kw, sec=round(time.time() - t, 1), **o)

if __name__ == '__main__':
    S, Y = int(sys.argv[1]), int(sys.argv[2]); out = sys.argv[3] if len(sys.argv) > 3 else OUT
    table = [dict(d=d, s=s, best=float(mt.build(d, s).best.mean()), live=float(mt.build(d, s).live.mean()), yesterday=float(mt.build(d, s).yesterday.mean()),
                  perfect=float(mt.build(d, s).perfect.mean()), qstar=mt.build(d, s).qstar.tolist()) for d in WALK for s in RET]
    J = jobs(S, Y); print(len(J), 'worlds', flush=True); R = []
    with mp.get_context('fork').Pool(4) as p:
        for k, o in enumerate(p.imap_unordered(one, J, chunksize=1)):
            R.append(o)
            if k % 50 == 49: print(k + 1, time.strftime('%H:%M:%S'), flush=True); json.dump(dict(table=table, worlds=R), open(out, 'w'))
    json.dump(dict(table=table, worlds=R), open(out, 'w')); print('done', len(R))
