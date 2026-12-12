"""E1 driver. Usage: python mc_e1.py OUT.jsonl NPROC [REPS]. Resumable. One line per (R,S) cell."""
import sys, os, json, time, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import e1

RS = (1, 3, 10, 25, 50, 100, 150, 300, 600, 1000, 3000)
SS = (0.5, 1, 2, 3)
TAUS = (2.0, 0.5, 8.0)
SEED = 101


def work(a):
    R, S, tau, reps = a
    t0 = time.time()
    o = e1.run_cell(R, S, reps, SEED, RS.index(R) * 100 + SS.index(S) * 10 + TAUS.index(tau), tau=tau)
    d = dict(R=R, S=S, tau=tau, reps=reps, fs=e1.fs_list(), FB=e1.FB, LS=e1.LS, kaps=e1.KAPS, secs=round(time.time() - t0, 2))
    for k in ('persist', 'oracle', 'solo', 'inst'):
        d[k] = np.round(o[k], 5).tolist()
    al = o['alive']
    d['alive'] = [[''.join('1' if z else '0' for z in al[i, :, j]) for j in range(al.shape[2])] for i in range(al.shape[0])]
    d['growth_mean'] = np.round(o['growth'].mean(1), 5).tolist()
    return json.dumps(d)


def main():
    out = sys.argv[1]; nproc = int(sys.argv[2]); reps = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    done = set()
    if os.path.exists(out):
        for ln in open(out):
            try:
                d = json.loads(ln); done.add((d['R'], d['S'], d['tau']))
            except Exception:
                pass
    jobs = [(R, S, tau, reps) for tau in TAUS for R in RS for S in SS if (R, S, tau) not in done]
    print(f'{len(jobs)} cells to run, {len(done)} done', flush=True)
    t0 = time.time()
    with mp.Pool(nproc) as pool, open(out, 'a') as f:
        for i, ln in enumerate(pool.imap(work, jobs)):
            f.write(ln + '\n'); f.flush()
            print(f'cell {i + 1}/{len(jobs)} {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
