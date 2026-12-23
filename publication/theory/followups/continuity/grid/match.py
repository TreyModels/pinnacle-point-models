import grid as m,numpy as np,sys,csv,pandas as pd
b=int(sys.argv[1])
qa=m.calibrated_adult_survival(10,m.QJ_REF,m.TARGET_LIFETIME)
def simulate(seed,r,d,t):
 u=np.random.default_rng([seed,935]).random((1000,40))
 v=m.core(6,4,2,u,seed,10,m.QJ_REF,qa,float(d),0,10,t,1,0,0.,0.,0.,0.,float(b),r)
 return [seed,b,r,t,d,v[5],v[7],v[18]/v[14]]
x=pd.read_csv(f'b{b}.csv')
with open(f'm{b}.csv','w') as f:
 w=csv.writer(f);w.writerow('seed budget retry start dose continuous adult used'.split())
 for r in [1,3,5,10]:
  target=x[(x.start==10)&(x.retry==r)].used.mean()
  lo,hi=0.,12.
  for i in range(9):
   d=(lo+hi)/2
   if np.mean([simulate(s,r,d,0)[-1] for s in range(2520000,2520020)])<target:lo=d
   else:hi=d
  for s in range(2530000,2530300):
   w.writerow(simulate(s,r,(lo+hi)/2,0));w.writerow(simulate(s,r,12.,10))
  f.flush()
