import numpy as np,pandas as pd
x=pd.read_csv('runs.csv'); rng=np.random.default_rng(1045)
metrics=['available','adult_available','continuity','adult_continuity','acquisitions','exposed','unexposed','founder_linked','exposures','pred_absent','founder_absent','post_absent','mortality_losses','recovered_next']
records=[]
for a,b in [('E','A'),('early','late')]:
 z=x[x.arm==a].set_index('seed')[metrics].join(x[x.arm==b].set_index('seed')[metrics],lsuffix='_a',rsuffix='_b')
 n=len(z); ix=rng.integers(0,n,(10000,n))
 for k in metrics:
  d=(z[k+'_a']-z[k+'_b']).to_numpy(); v=d[ix].mean(axis=1)
  records.append([a,b,k,n,d.mean(),*np.quantile(v,[.025,.975])])
pd.DataFrame(records,columns=['arm','reference','metric','pairs','difference','lower95','upper95']).to_csv('paired.csv',index=False)
x.groupby('arm')[metrics].mean().to_csv('means.csv')
print(x.groupby('arm')[metrics].mean().round(3).to_string())
print(pd.read_csv('paired.csv').round(3).to_string(index=False))
