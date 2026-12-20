import pandas as pd,numpy as np
S=pd.concat([pd.read_csv(f+'.csv') for f in ('sweep','refine')])
C=pd.concat([pd.read_csv(f+'.csv') for f in ('cost','extra')])
def summary(d,keys,file):
 assert not d.duplicated(keys+['seed']).any()
 g=d.groupby(keys)
 m=g.mean().drop(columns='seed')
 n=m['runs']=g.size()
 for k in ['continuous','adult_continuous','late','adult_late']:
  v=m[k]; z=1.96; mid=(v+z*z/(2*n))/(1+z*z/n); margin=z*np.sqrt(v*(1-v)/n+z*z/(4*n*n))/(1+z*z/n)
  m[k+'_lower']=mid-margin;m[k+'_upper']=mid+margin
 m.to_csv(file+'.csv',float_format='%.7f')
 return m.reset_index()
a=summary(S,['skills','steps','people','youth'],'grid')
b=summary(C,['case','people','cap','youth'],'cost_summary')
print(len(S),len(C))
print(a[(a.steps==4)].pivot_table(index=['skills','youth'],columns=a.people/a.skills,values='continuous'))
print(b[(b.people==25)&(b.youth==10)].pivot(index='case',columns='cap',values='available').round(4))
print(b[(b.people==40)&(b.youth==10)].pivot(index='case',columns='cap',values='continuous').round(4))
rng=np.random.default_rng(1735001)
res=[]
for (c,n),d in C.groupby(['case','people']):
 for metric in ['available','continuous','adult_available','adult_continuous','output','premium']:
  h=d.pivot(index='seed',columns=['cap','youth'],values=metric)
  idx=rng.integers(len(h),size=(5000,len(h)))
  def record(label,x):
   res.append([c,n,metric,label,x.mean(),*np.quantile(x.values[idx].mean(1),[.025,.975])])
  for l in d.cap.unique():record('practice at cap '+str(l),h[l,10]-h[l,0])
  for l,r in ([(-1,0),(-1,6)] if c=='check' else [(2,1),(3,2),(6,2),(1,-1)]):
   v=h[l]-h[r]
   for t in (0,10):record(f'{l} minus {r} youth {t}',v[t])
   record(f'{l} minus {r} change',v[10]-v[0])
pd.DataFrame(res,columns=['case','people','metric','comparison','estimate','lower','upper']).to_csv('paired.csv',index=False,float_format='%.7f')
