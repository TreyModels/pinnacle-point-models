import ledger as m, numpy as np,pandas as pd
data=[]
for seed in range(2412000,2412500):
 u=np.random.default_rng([seed,935]).random((1000,40))
 for t,d in [(0,3.90),(0,12.),(10,12.)]:
  v=m.core(6,4,2,u,seed,10,m.QJ_REF,m.calibrated_adult_survival(10,m.QJ_REF,m.TARGET_LIFETIME),d,0,10,t,1,0,0.,0.,0.,0.)
  data.append([seed,t,d,v[5],v[7],v[9],v[1],v[18]/v[14],v[19]/v[14]])
x=pd.DataFrame(data,columns='seed start dose continuous adult late available used taught'.split())
x.to_csv('matched.csv',index=False)
print(x.groupby(['start','dose']).mean().T)
ix=np.random.default_rng(240102).integers(500,size=(10000,500))
for field in x.columns[3:]:
 h=x.pivot(index='seed',columns=['start','dose'],values=field)
 for d in [3.9,12.]:
  a=(h[0,d]-h[10,12.]).values
  print(field,d,a.mean(),np.quantile(a[ix].mean(1),[.025,.975]))
