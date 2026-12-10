"""Year-by-year history of 10 bands over 2,000 years for the page's prophet animation.

Runs models/prophet/prophet.py run() once with the P9 'secret rite + weak lore, mild deference' arm
(s='3.0', f0=0.05, secret=True, lore=True, lam=1.0, delta=0.02; other settings at their defaults, seed=1)
and writes the optional per-year log to results/band_history.json.

Usage (from the repository root):  nice -n 10 python3 scripts/run_band_history.py
prophet.py reads daily_gain.json from the working directory, so the script runs inside models/prophet/.
"""
import json, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PD = os.path.join(ROOT, 'models', 'prophet')
os.chdir(PD); sys.path.insert(0, PD)
import prophet

SETTINGS = dict(s='3.0', f0=0.05, secret=True, lore=True, lam=1.0, delta=0.02, seed=1, B=10, Y=2000)

if __name__ == '__main__':
    t0 = time.time(); log = []
    summary = prophet.run(log=log, **SETTINGS)
    out = dict(settings=SETTINGS, defaults_note='all other run() arguments at their defaults in prophet.py',
               fields=dict(leader_full='band leader (highest standing adult, with incumbency) holds all four tide pieces; null = no adults',
                           leader_pieces='number of the four pieces the leader holds',
                           lore='band lore level L after that year\'s decay and mixing',
                           pop='band headcount at year end', full_holders='adults in the band holding all four pieces'),
               summary=summary, years=log, runtime_s=round(time.time() - t0, 1))
    json.dump(out, open(os.path.join(ROOT, 'results', 'band_history.json'), 'w'), separators=(',', ':'))
    print('done in %.0f s' % (time.time() - t0)); print(json.dumps(summary, indent=1))
