"""EXPLORATORY runs for P19, designed AFTER seeing the pre-registered results (12 Dec 2026).
Not part of the pre-registered verdicts. Reason: in every pre-registered world the rite died within about 25-270 years,
before any story held a true pair, so the pre-registered arms mostly compared a seeded story against nothing.
These runs ask (a) does the story alone do the work, (b) does a cult that cannot die (band practices fixed) beat
contact and an empty cult, (c) in a harder world where plain contact does not saturate the main measure.
Usage: python explore_p19.py"""
import os, json, multiprocessing as mp
import cult
from run_p19 import OUT, nd

FIX = dict(q_copy=0.0, prac_loss=0.0, prac_gain=0.0)

def job(spec):
    s = dict(spec); tag = s.pop('tag'); arm = s.pop('xarm'); world = s.pop('world')
    if arm == 'none': s['arm'] = 'none'
    elif arm == 'story_only': s.update(arm='tide', seed_rite=False)
    elif arm == 'fixed_tide': s.update(arm='tide', **FIX)
    elif arm == 'fixed_tide_nomarks': s.update(arm='tide', marks=False, **FIX)
    elif arm == 'fixed_secret': s.update(arm='tide', secret=True, **FIX)
    elif arm == 'fixed_contact': s.update(arm='contact', replay_of={}, **FIX)
    elif arm == 'fixed_empty': s.update(arm='empty', replay_of={}, **FIX)
    out = cult.run_cell(s)
    return dict(tag=tag, xarm=arm, world=world, **{k: v for k, v in spec.items() if k not in ('tag', 'xarm', 'world')}, **out)

if __name__ == '__main__':
    N = nd()
    worlds = {
        'default': dict(n_d=N),
        'default_8seed': dict(n_d=N, n_seed=8),
        'hard': dict(n_d=4 * N, B=10, contact_mult=0.25),
        'hard_allcoast': dict(n_d=4 * N, B=10, contact_mult=0.25, n_seed=4),
    }
    arms = ['none', 'story_only', 'fixed_tide', 'fixed_contact', 'fixed_empty', 'fixed_tide_nomarks', 'fixed_secret']
    specs = []
    for wn, wp in worlds.items():
        for arm in arms:
            if (wn.endswith('8seed') or wn.endswith('allcoast')) and arm in ('none', 'story_only'): continue
            for seed in range(1, 41):
                specs.append(dict(tag='explore', world=wn, xarm=arm, sigma=0.3, secret=False, must=True, seed=seed, **wp))
    with mp.Pool(4) as pool, open(os.path.join(OUT, 'p19_explore.jsonl'), 'w') as f:
        for i, r in enumerate(pool.imap_unordered(job, specs, chunksize=1)):
            f.write(json.dumps(r) + '\n'); f.flush()
            if i % 100 == 0: print(i, len(specs), flush=True)
