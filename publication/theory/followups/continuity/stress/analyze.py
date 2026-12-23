import pandas as pd, numpy as np
d=pd.read_csv('stress.csv')
assert len(d)==5400
ix=np.random.default_rng(23189).integers(100,size=(10000,100))
out=[]
for (e,c),s in d.groupby(['engine','cost']):
 for k in ('continuity','adult','availability'):
  h=s.pivot(index='seed',columns='start',values=k);assert not h.isna().any().any()
  x=(h[0]-h[10]).values
  out.append([e,c,k,*h.mean().values,x.mean(),*np.quantile(x[ix].mean(axis=1),[.025,.975])])
q=pd.DataFrame(out,columns='engine cost metric none early delayed gap lower upper'.split());q.to_csv('summary.csv',index=False); print(q.query('metric=="continuity"').round(3).to_string(index=False))
