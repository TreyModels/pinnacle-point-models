import numpy as np,pandas as pd
for prefix,n in [('b',200),('m',300)]:
 x=pd.concat([pd.read_csv(f'{prefix}{b}.csv') for b in [50,75,100,150,200]])
 k=['budget','retry','start']
 assert not x.duplicated(k+['seed']).any() and x.groupby(k).size().eq(n).all() and len(x)==(20000 if prefix=='b' else 12000)
 x.groupby(k).mean().drop(columns='seed').to_csv(prefix+'means.csv')
 ix=np.random.default_rng(520).integers(n,size=(5000,n))
 rows=[]
 for (b,r),g in x.groupby(k[:2]):
  h=g.pivot(index='seed',columns='start')
  row=[b,r]
  for col in ['continuous','adult','used']:
   a=h[col,0].values; z=h[col,10].values; d=a-z
   row.extend([a.mean(),z.mean(),d.mean(),*np.quantile(d[ix].mean(1),[.025,.975])])
  rows.append(row)
 y=pd.DataFrame(rows,columns=k[:2]+[c+s for c in ['all','adult','use'] for s in ['0','10','diff','lo','hi']])
 y.to_csv(prefix+'diff.csv',index=False)
 print(y[['budget','retry','alldiff','alllo','allhi','adultdiff','usediff']].round(3).to_string(index=False))
