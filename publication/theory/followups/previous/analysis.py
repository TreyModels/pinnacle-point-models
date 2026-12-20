import pandas as pd,numpy as np,glob
cols=['N','seed','arm','model']+[a+b for a in ['late_','continuous_','latecontinuous_'] for b in ['original','pool','adult_original','adult_pool']]
d=pd.concat([pd.read_csv(f,names=cols) for f in glob.glob('n*.csv')]).sort_values(cols[:4])
m=d.groupby(['N','model','arm']).mean().drop(columns='seed')
m.to_csv('means.csv')
print(m.loc[25].iloc[:,[0,1,2,3,5,9]].round(4))
r=np.random.default_rng(203100).integers(50,size=(10000,50))
out=[]
for n,g in d.groupby('N'):
 def v(k,c='pool'):return g[g.model==k].pivot(index='seed',columns='arm',values='late_'+c).values.T
 for name,x in [('solo',v('S')-v('G','original')),('pooled',v('S')-v('G')),('guided',v('S')-v('D')),('adult_solo',v('S','adult_pool')-v('G','adult_original')),('adult_pool',v('S','adult_pool')-v('G','adult_pool'))]+[(k,v(k)-v('G','original')) for k in ['E10','E25','E50']]:
  for j,z in enumerate([*x,x[1]-x[0],x[2]-x[0]]):
   out.append([n,name,j,z.mean(),*np.quantile(z[r].mean(1),[.025,.975])])
a=pd.DataFrame(out,columns=['N','comparison','contrast','estimate','lo','hi'])
a.to_csv('contrasts.csv',index=False)
print(a[(a.N==25)&(a.comparison.isin(['solo','pooled','guided','adult_solo']))].round(5))
for k,h in a.groupby('comparison'):
 b=h.pivot(index='N',columns='contrast',values='estimate')
 print(k,[list(b.index[(b[0]<0)&(b[i]>0)]) for i in [1,2]])
t=pd.read_csv('t1.csv')
for q in [.1,.25,.5,.75]: t[str(q)]=t.late>=q
t.groupby(['b_star','init_state','N','arm'])[['never_zero','0.1','0.25','0.5','0.75']].mean().to_csv('thresholds.csv')
print(t.groupby('b_star')[['0.1','0.25','0.5','0.75']].mean())
