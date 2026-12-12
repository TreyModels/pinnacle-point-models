"""P22 driver. Usage: python mc_p22.py OUT.jsonl NPROC [REPS]
One JSON line per (R, S, tau, learn_age) cell, with per-rep payoffs. Resumable: finished cells are skipped.
Run with OMP/MKL/OPENBLAS_NUM_THREADS=1 under nice."""
import sys, os, json, time, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import p22

RS = (0.04, 0.5, 1, 2, 3, 5, 7, 10, 15, 25, 35, 50, 70, 100, 150, 300, 600, 1000, 3000)
SS = (0.25, 0.5, 0.75, 1, 1.5, 2, 3, 5)
FS = (0.5, 0.7, 0.8, 0.9, 0.95, 0.99)
TAUS = (2.0, 0.5, 8.0)         # main first
LAS = (15, 5)
SEED = 22


def key(R, S, tau, la):
    return f'{R}|{S}|{tau}|{la}'


def tasks():
    T = []
    for tau, la in ((2.0, 15), (0.5, 15), (8.0, 15), (2.0, 5)):
        for R in RS:
            T.append((R, tau, la))
    return T


def work(args):
    R, tau, la, todo, reps = args
    cid = RS.index(R) * 10 + TAUS.index(tau)
    lines = []
    for S in todo:
        t0 = time.time()
        surv = (tau == 2.0 and la == 15)
        o = p22.run_cell(R, S, tau, la, reps, SEED, FS, cell_id=cid, survival=surv)
        d = dict(R=R, S=S, tau=tau, la=la, reps=reps, fs=list(FS), secs=round(time.time() - t0, 2))
        for k, v in o.items():
            if k == 'surv_names':
                d[k] = v
            elif k == 'alive':        # (variant, rep, arm) -> one 0/1 string per variant and arm
                d[k] = [[''.join('1' if z else '0' for z in v[i, :, j]) for j in range(v.shape[2])] for i in range(v.shape[0])]
            elif k == 'growth':       # per-rep for the main variant, means for the others
                d['growth_main'] = np.round(v[0].T, 4).tolist()
                d['growth_mean'] = np.round(v.mean(1), 5).tolist()
            else:
                d[k] = np.round(v, 5).tolist()
        lines.append(json.dumps(d))
    return lines


def main():
    out = sys.argv[1]; nproc = int(sys.argv[2]); reps = int(sys.argv[3]) if len(sys.argv) > 3 else 400
    done = set()
    if os.path.exists(out):
        for ln in open(out):
            try:
                d = json.loads(ln); done.add(key(d['R'], d['S'], d['tau'], d['la']))
            except Exception:
                pass
    jobs = []
    for R, tau, la in tasks():
        todo = [S for S in SS if key(R, S, tau, la) not in done]
        if todo:
            jobs.append((R, tau, la, todo, reps))
    print(f'{len(jobs)} tasks to run, {len(done)} cells done', flush=True)
    t0 = time.time()
    with mp.Pool(nproc) as pool, open(out, 'a') as f:
        for i, lines in enumerate(pool.imap(work, jobs)):
            for ln in lines:
                f.write(ln + '\n')
            f.flush()
            print(f'task {i + 1}/{len(jobs)} done, {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
