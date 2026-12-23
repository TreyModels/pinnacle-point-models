import pandas as pd,numpy as np
x=pd.read_csv('runs.csv'); rng=np.random.default_rng(12345)
metrics=['available','adult_available','continuity','adult_continuity','late','adult_late']
x.groupby(['engine','regime','start'])[metrics].agg(['mean','count']).to_csv('means.csv')
rows=[]
for (eng,reg),g in x.groupby(['engine','regime']):
 for metric in metrics:
  p=g.pivot(index='seed',columns='start',values=metric).dropna()
  for a,b in [(0,10),(10,-10),(0,-10)]:
   d=(p[a]-p[b]).to_numpy(); ix=rng.integers(0,len(d),size=(5000,len(d))); q=np.quantile(d[ix].mean(axis=1),[.025,.975]); rows.append([eng,reg,metric,a,b,len(d),d.mean(),*q])
pd.DataFrame(rows,columns=['engine','regime','metric','start_a','start_b','n','diff','lo','hi']).to_csv('contrasts.csv',index=False)
print(pd.DataFrame(rows,columns=['engine','regime','metric','a','b','n','diff','lo','hi']).query("metric in ['continuity','adult_continuity'] and a == 0 and b == 10").to_string(index=False))
