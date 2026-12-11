"""P16 follow-up checks, chosen after seeing stage 1. Writes results/p16_checks.json."""
import json, multiprocessing as mp
import mc_medium as mc
J = []
for sd in range(1, 7):
    for s in (3.0, 4.5):
        J += [('tide_easy', r, 1.0, s, sd, 3000, dict(disc_all=0.03)) for r in '0124']
        J += [('rare_lessons', r, 1.0, s, sd, 3000, dict(lesson_p=q)) for q in (0.05, 0.01) for r in ('1', '2', '3', '3b', '4')]
    J += [('herd_hard', r, 1.0, 3.0, sd, 3000, dict(skill='herd', tol=0.1, disc_all=0.002)) for r in '0124']
if __name__ == '__main__':
    with mp.get_context('fork').Pool(4) as p: R = p.map(mc.one, J, chunksize=1)
    json.dump(dict(worlds=R), open('../../results/p16_checks.json', 'w')); print(len(R))
