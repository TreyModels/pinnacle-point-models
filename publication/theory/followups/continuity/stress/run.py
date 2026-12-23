from pathlib import Path
import numpy as np,importlib,csv
with open('stress.csv','w') as f:
 w=csv.writer(f);w.writerow('engine cost seed start continuity adult availability'.split())
 for name in ['feedback','bandit','copy_process']:
  s=Path(name+'.py').read_text().replace('regime: int, mortality_age','unit, regime: int, mortality_age').replace('effort[i]>=10.0','effort[i]>=unit').replace('effort[i]-=10.0','effort[i]-=unit')
  assert s.count('unit, regime')==1 and '>=unit' in s and '-=unit' in s
  Path(name+'_test.py').write_text(s)
  m=importlib.import_module(name+'_test')
  for seed in range(2413000,2413100):
   u=np.random.default_rng([seed,935]).random((1000,40))
   for cost in range(5,31,5):
    for start in (-10,0,10):
     v=m.core(6,4,2,u,seed,10,m.QJ_REF,m.calibrated_adult_survival(10,m.QJ_REF,m.TARGET_LIFETIME),float(cost),0,10,start,0,0,0.,0.,0.,0.)
     w.writerow([name,cost,seed,start,v[5],v[7],v[1]])
