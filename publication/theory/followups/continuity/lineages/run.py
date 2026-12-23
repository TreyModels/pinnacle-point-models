import numpy as np,csv,time
import expanded,shift,tracked_expanded,tracked_shift
N=40; years=1000
qa0=expanded.calibrated_adult_survival(0,expanded.QJ_REF,expanded.TARGET_LIFETIME)
qa10=expanded.calibrated_adult_survival(10,expanded.QJ_REF,expanded.TARGET_LIFETIME)
columns='available adult_available continuity adult_continuity late adult_late'.split()
met='acquisitions exposed unexposed founder_linked exposures pred_absent founder_absent post_absent mortality_losses recovered_next'.split()
with open('runs.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['seed','arm']+columns+met)
 for seed in range(2314000,2314100):
  u=np.random.default_rng([seed,935]).random((years,N))
  for arm in ('A','E','early','late'):
   if arm in ('A','E'):
    tau=0 if arm=='A' else 10; mort=tau; qa=qa0 if arm=='A' else qa10
    args=(6,4,2,u,seed,tau,expanded.QJ_REF,qa,int(arm=='E'),mort,arm=='E',0,0,0.,0.,0.,0.)
    original=expanded.core(*args); v=tracked_expanded.core(*args)
   else:
    args=(6,4,2,u,seed,10,shift.QJ_REF,qa10,0,10,0 if arm=='early' else 10,0,0,0.,0.,0.,0.)
    original=shift.core(*args); v=tracked_shift.core(*args)
   assert np.array_equal(original,v[:14]),(seed,arm,original,v[:14])
   assert v[14] == v[15]+v[16] and v[17]<=v[15]
   w.writerow([seed,arm,*v[[1,3,5,7,9,11]],*v[14:]]);f.flush()
  if seed%10==0: print(seed,flush=True)
