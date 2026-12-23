import csv,numpy as np,shift,expanded,ledger,info,sys
def go(kind):
 timing=kind=='timing'
 with open(kind+'.csv','w') as f:
  w=csv.writer(f)
  w.writerow(('seed n schedule dose continuity adult late availability births offered mastered blocked used taught absent acquired early first' if timing else 'seed n schedule cap mode continuity late availability').split())
  for n in ([40] if timing else [25,40]):
   for ix in range(200):
    seed=(2410000 if timing else 2411000)+ix
    u=np.random.default_rng([seed,935]).random((1000,n))
    err=np.random.default_rng([seed,938]).integers(-2,3,(1000,n,6),dtype=np.int32)
    for t in ([-10,0,10] if timing else [0,10]):
     tau=10 if timing else t
     for cap in ([-1] if timing else [-1,1,6]):
      a=(6,4,2 if cap<0 else 0,u,seed,tau,shift.QJ_REF,shift.calibrated_adult_survival(tau,shift.QJ_REF,shift.TARGET_LIFETIME))
      b=(0 if timing else int(t>0),tau,t if timing else t>0,1,max(cap,0),0.,0.,0.,0.)
      if timing:
       for dose in ([12.,9.,6.,3.] if t==0 else [12.]):
        v=ledger.core(*a,dose,*b)
        if dose==12 and ix<5:assert np.array_equal(v[:14],shift.core(*a,*b))
        l=v[14:];assert l[1]<=l[0]*10*dose and l[1]+1e-6>=sum(l[2:5]) and l[5]+l[6]<=l[4]+1e-6
        w.writerow([seed,n,t,dose,v[5],v[7],v[9],v[1],*l])
      else:
       for mode in [0,1,5,10,-1,-2,-3]:
        v=info.core(*a,mode,err,*b)
        if ix<3 and mode==0:assert np.array_equal(v,expanded.core(*a,*b))
        w.writerow([seed,n,t,cap,mode,v[5],v[9],v[1]])
    if ix%20==0:f.flush()
if __name__=='__main__':go(sys.argv[1])
