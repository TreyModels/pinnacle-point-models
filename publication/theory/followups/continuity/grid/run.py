import grid as m,numpy as np,sys,csv
b=int(sys.argv[1])
qa=m.calibrated_adult_survival(10,m.QJ_REF,m.TARGET_LIFETIME)
with open(f'b{b}.csv','w') as f:
 w=csv.writer(f); w.writerow('seed budget retry start continuous adult available used blocked'.split())
 for seed in range(2510000,2510200):
  u=np.random.default_rng([seed,935]).random((1000,40))
  for r in [1,3,5,10]:
   for t in [-1,0,5,10,15]:
    v=m.core(6,4,2,u,seed,10,m.QJ_REF,qa,12. if t>=0 else 0.,0,10,t,1,0,0.,0.,0.,0.,float(b),r)
    w.writerow([seed,b,r,t,v[5],v[7],v[1],v[18]/v[14],v[17]/v[14]])
  f.flush()
