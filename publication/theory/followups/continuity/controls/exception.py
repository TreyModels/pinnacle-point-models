# Fresh post-inspection confirmation of the no-trace reversal. No repetition across irrelevant rho/dwell cells.
import controls_runner as r
import numpy as np,pandas as pd
rows=[]
for c in r.configs():
 if c['benchmark']=='B' and c['scaffold']=='none' and c['life']=='constant' and c['dwell']==1 and c['rho']==.5:
  for seed in range(2414000,2414200):
   for arm in (0,2):rows.append(r.world((c,seed,10,arm,0.)))
x=pd.DataFrame(rows);x.to_csv('exception.csv',index=False)
ix=np.random.default_rng(2297).integers(200,size=(10000,200))
for k,d in x.groupby('cost'):
 h=d.pivot(index='seed',columns='arm',values='late')
 a=(h[0]-h[2]).values
 print(k,h.mean().values,a.mean(),np.quantile(a[ix].mean(axis=1),[.025,.975]))
