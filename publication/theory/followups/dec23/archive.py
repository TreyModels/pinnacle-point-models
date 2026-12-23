from pathlib import Path
import numpy as np,pandas as pd
root=Path(__file__).resolve().parent.parent/'study'
d=pd.concat([pd.read_csv(root/f) for f in ['cost.csv','extra.csv']])
def arm(case,cap,youth,n=40):
 return d[(d.case==case)&(d.cap==cap)&(d.youth==youth)&(d.people==n)].set_index('seed').sort_index()
def show(v):
 assert v.index.is_unique and not v.isna().any()
 x=v.to_numpy(); print(len(x),v.mean(),np.quantile(np.random.default_rng(2312).choice(x,(20000,len(x))).mean(axis=1),[.025,.975]))
for t in [0,10]:
 a=arm('check',-1,t);print(t,a[['available','continuous','late','adult_late']].mean(),((a.late==0)&(a.available>=.95)).sum())
show(arm('check',-1,10).late-arm('check',-1,0).late)
def backup(c):
 return arm(c,2,10).continuous-arm(c,1,10).continuous
show(backup('highoverload')-backup('overload'))
for t in [0,10]:
 print(arm('check',-1,t,25)[['available','continuous','late']].mean(),arm('check',0,t,25)[['available','continuous','late']].mean())
for t in [0,10]:
 a=arm('base',1,t,25);b=arm('base',-1,t,25)
 print('One skill flexible vs assigned',t,a.available.mean(),b.available.mean())
 show(a.available-b.available)
s=pd.concat([pd.read_csv(root/f) for f in ['sweep.csv','refine.csv']])
ix=np.random.default_rng(23122026).integers(200,size=(10000,200))
for k in sorted(s.skills.unique()):
 for t in (0,10):
  m=s[(s.steps==4)&(s.skills==k)&(s.youth==t)].pivot(index='seed',columns='people',values='continuous')
  assert len(m)==200 and not m.isna().any().any()
  h=m.values[ix].mean(axis=1)>=.9
  print(k,t, pd.Series(np.where(h.any(axis=1),m.columns.values[h.argmax(axis=1)],-1)).value_counts().to_dict())
