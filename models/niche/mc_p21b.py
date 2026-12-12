"""P21b driver (docs/prereg/p21b_marks.md): trace arm only, priced slots, L = 3, G_meet = 1.
Baseline worlds are reused from results/p21/p21_worlds.jsonl (marks do not touch the baseline arm).
Usage: nice -n 10 python mc_p21b.py OUT.jsonl NPROC [SEEDS]      Resumable: finished tasks are skipped.
Order: seed by seed, so a cut-off run stays paired."""
import sys, os, json, time, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p21

QS = (0.0, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0)       # share of marks that name the (true) leading cue
NOISE = (0.0, 0.1, 0.2, 0.35, 0.5)               # share of naming marks that name a wrong cue
PTS = (0.25, 0.5, 0.75, 1.0)                     # share of searches that follow a mark (q_point)


def cells():
    out = []
    for M in (1024, 16384):                       # full cross
        out.append((M, 0.0, 0.0, 0.5))            # q = 0: all marks say "ate here"; noise and pointer have no effect
        for q in QS[1:]:
            for nz in NOISE:
                for pt in PTS: out.append((M, q, nz, pt))
    out.append((64, 0.0, 0.0, 0.5))               # easy search: reduced grid (pointer 0.5, noise 0 and 0.2)
    for q in QS[1:]:
        for nz in (0.0, 0.2): out.append((64, q, nz, 0.5))
    return out


def tasks(seeds):
    return [dict(kind='p21b', arm='trace', slots='priced', L=3, M=M, G_meet=1.0, q_name=q, mark_noise=nz, q_point=pt, seed=s)
            for s in range(1, seeds + 1) for (M, q, nz, pt) in cells()]


def one(t):
    t0 = time.time(); kw = {k: v for k, v in t.items() if k != 'kind'}
    try:
        r = p21.summarize(p21.run(**kw))
    except Exception as e:
        import traceback
        return dict(task=t, error=repr(e), tb=traceback.format_exc())
    r['task'] = t; r['secs'] = round(time.time() - t0, 1); return r


if __name__ == '__main__':
    out = sys.argv[1]; npr = int(sys.argv[2]); seeds = int(sys.argv[3]) if len(sys.argv) > 3 else 25
    done = set()
    if os.path.exists(out):
        for line in open(out):
            try:
                d = json.loads(line)
                if 'error' not in d: done.add(json.dumps(d['task'], sort_keys=True))
            except Exception: pass
    T = [t for t in tasks(seeds) if json.dumps(t, sort_keys=True) not in done]
    if os.environ.get('LIMIT'): T = T[:int(os.environ['LIMIT'])]
    print('tasks', len(T), 'already', len(done), time.strftime('%H:%M:%S'), flush=True)
    with mp.Pool(npr) as pool, open(out, 'a') as f:
        for k, o in enumerate(pool.imap_unordered(one, T, chunksize=1)):
            f.write(json.dumps(o) + '\n'); f.flush()
            if k % 100 == 0: print(k, time.strftime('%H:%M:%S'), flush=True)
    print('done', time.strftime('%H:%M:%S'), flush=True)
