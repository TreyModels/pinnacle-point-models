from pathlib import Path
import sys, csv, importlib
import numpy as np
p=Path(__file__).resolve().parents[1]/'inputs'
sys.path.insert(0,str(p))
import shift as original
src=(p/'shift.py').read_text()
# A supported youth receives the paid youth grant; adults are not subject to juvenile allocation.
old='bonus = A if bonus_on<=age[i]<bonus_on+10 else 0.0'
new='bonus = A if bonus_on<=age[i]<bonus_on+10 and (regime==0 or age[i]>=tau or support[i]) else 0.0'
assert src.count(old)==1
src=src.replace(old,new)
variants={'baseline':src,'partial':src.replace('need[i] = 1.0 + np.floor(np.random.random() * rank)','need[i] = 1.0 + np.floor(np.random.random() * rank * 0.75)'), 'reinforcement':src.replace('effort[i] += step * mult','effort[i] += step * mult * (1.0 + 0.5 * effort[i] / rank)').replace('needed = max(0.0, need[i] - effort[i]) / mult','needed = max(0.0, need[i] - effort[i]) / (mult * (1.0 + 0.5 * effort[i] / rank))'), 'imperfect':src.replace('m = TEACH_MULT','m = 1.5')}
for k,v in variants.items(): Path(k+'.py').write_text(v)
mods={k:importlib.import_module(k) for k in variants}
qa=original.calibrated_adult_survival(10,original.QJ_REF,original.TARGET_LIFETIME)
end=(0,0,0.,0.,0.,0.)
# Reproduce archived values on three original seeds, all timing conditions.
with open(p/'timing.csv') as f:
 rows=list(csv.DictReader(f))
for row in [x for x in rows if int(x['seed']) in (2313000,2313001,2313002)]:
 seed=int(row['seed']); start=int(row['start']); u=np.random.default_rng([seed,935]).random((1000,40))
 args=(6,4,2,u,seed,10,original.QJ_REF,qa,0,10,start,*end)
 v=original.core(*args)[[1,3,5,7,9,11]]
 assert np.allclose(v,[float(row[k]) for k in ('available','adult_available','continuity','adult_continuity','late','adult_late')],rtol=0,atol=1e-12)
 assert np.array_equal(v,mods['baseline'].core(*args)[[1,3,5,7,9,11]])
print('Original and free baseline reproduce all 9 archived values',flush=True)
with open('runs.csv','w',newline='') as f:
 w=csv.writer(f); w.writerow(['seed','engine','regime','start','available','adult_available','continuity','adult_continuity','late','adult_late'])
 for seed in range(2314000,2314100):
  u=np.random.default_rng([seed,935]).random((1000,40))
  for engine,m in mods.items():
   for regime in (0,1):
    for start in (-10,0,10):
     args=(6,4,2,u,seed,10,m.QJ_REF,qa,regime,10,start,*end)
     v=m.core(*args)
     w.writerow([seed,engine,regime,start,*v[[1,3,5,7,9,11]]])
  if seed%10==9: print('seed',seed,flush=True);f.flush()
