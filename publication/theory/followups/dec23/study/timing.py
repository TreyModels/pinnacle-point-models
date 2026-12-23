from pathlib import Path
src=Path('expanded.py').read_text()
old='bonus = A if (bonus_on and support[i] and age[i] < tau) else 0.0'
assert src.count(old)==1
Path('shift.py').write_text(src.replace(old,'bonus = A if bonus_on<=age[i]<bonus_on+10 else 0.0'))
import shift as m, numpy as np, csv, expanded
with open('timing.csv','w') as f:
 w=csv.writer(f);w.writerow('seed start available adult_available continuity adult_continuity late adult_late'.split())
 for seed in range(2313000,2313200):
  u=np.random.default_rng([seed,935]).random((1000,40))
  args=(6,4,2,u,seed,10,m.QJ_REF,m.calibrated_adult_survival(10,m.QJ_REF,m.TARGET_LIFETIME),0,10)
  for start in [-10,0,10]:
   end=(0,0,0.,0.,0.,0.)
   v=m.core(*args,start,*end)
   if seed==2313000 and start<=0:assert np.array_equal(v,expanded.core(*args,start==0,*end))
   w.writerow([seed,start,*v[[1,3,5,7,9,11]]])
