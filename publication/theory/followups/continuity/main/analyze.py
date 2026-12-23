import pandas as pd,numpy as np
t=pd.read_csv('timing.csv')
assert len(t)==1200
ix=np.random.default_rng(241203).integers(200,size=(10000,200))
def ci(x):
 assert len(x)==200 and x.notna().all()
 return [x.mean(),*np.quantile(x.values[ix].mean(axis=1),[.025,.975])]
t['dead']=np.where(t.schedule<0,0,10*t.dose*t.births-t.offered)
t['remaining']=t.offered-t.mastered-t.blocked-t.used
for k in ['offered','dead','mastered','blocked','remaining','used','taught','absent','acquired','early','first']:t[k]/=t.births
tab=t.groupby(['schedule','dose']).mean().drop(columns='seed')
tab.to_csv('timing_means.csv')
print(tab.T.round(4))
o=[]
for k in ['continuity','adult','late','availability','used','taught','absent','early','first']:
 h=t.pivot(index='seed',columns=['schedule','dose'],values=k)
 for j in [3,6,9,12]:o.append([k,j,*ci(h[0,j]-h[10,12])])
pd.DataFrame(o,columns=['metric','early_dose_vs_12late','estimate','lower','upper']).to_csv('timing_ci.csv',index=False)
s=pd.read_csv('scarcity.csv')
assert len(s)==16800
out=[]
for (n,a),d in s.groupby(['n','schedule']):
 for metric in ['availability','continuity','late']:
  w=d.pivot(index='seed',columns=['cap','mode'],values=metric)
  for mode in [0,1,5,10,-2,-3,-1]:
   delta=w[1,mode]-w[-1,mode]
   out.append([n,a,metric,mode,w[-1,mode].mean(),w[1,mode].mean(),w[6,mode].mean(),*ci(delta),*ci(delta-w[1,0]+w[-1,0])])
z=pd.DataFrame(out,columns='n schedule metric mode assigned flex1 flex6 gap lower upper change lo hi'.split())
z.to_csv('scarcity_summary.csv',index=False,float_format='%.6f')
print(z.query('(n==25 and metric=="availability") or (n==40 and metric=="continuity")').round(4).to_string(index=False))
