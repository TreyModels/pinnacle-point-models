import numpy as np,pandas as pd
d=pd.read_csv('timing.csv')
assert len(d)==600
print(d.groupby('start').mean().T)
ix=np.random.default_rng(230012).integers(200,size=(10000,200))
for col in ['continuity','adult_continuity']:
 h=d.pivot(index='seed',columns='start',values=col)
 assert not h.isna().any().any()
 for a,b in [(0,10),(10,-10),(0,-10)]:
  x=(h[a]-h[b]).values
  print(col,a,b,x.mean(),np.quantile(x[ix].mean(axis=1),[.025,.975]))
