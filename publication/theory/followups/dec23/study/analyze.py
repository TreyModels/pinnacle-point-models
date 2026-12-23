import pandas as pd, numpy as np
d=pd.read_csv('runs.csv')
keys=['N','cap','founders','arm']
assert len(d)==24000 and d.groupby(keys).seed.nunique().eq(200).all()
cols=list(d)[5:]
s=d.groupby(keys)[cols].mean()
s.to_csv('means.csv')
print(s.loc[40,-1].round(4).to_string())
print(s.loc[25].query('arm in ["A","E"]')[['available','continuity']].round(4))
r=np.random.default_rng(230012)
ix=r.integers(200,size=(10000,200));out=[]
for (n,f),z in d.groupby(['N','founders']):
 for c in cols:
  h=z.pivot(index='seed',columns=['cap','arm'],values=c)
  def save(label,x):
   assert len(x)==200 and x.notna().all()
   out.append([n,f,c,label,x.mean(),*np.quantile(x.values[ix].mean(axis=1),[.025,.975])])
  for a,b in zip('ABCDEA','BCDEAE'):save('assigned '+b+' minus '+a,h[-1,b]-h[-1,a])
  for a in 'AE':
   for k in [0,1,6]:save('assigned minus '+str(k)+' '+a,h[-1,a]-h[k,a])
  save('change vs sequence',(h[-1,'E']-h[0,'E'])-(h[-1,'A']-h[0,'A']))
pd.DataFrame(out,columns=['N','founders','metric','contrast','estimate','lower','upper']).to_csv('contrasts.csv',index=False,float_format='%.6f')
