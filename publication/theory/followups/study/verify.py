from costcore import *
import original
for n in (25,40,50):
 for seed in (1733001,1733002):
  for t in (0,10):
   for a in (0,2):
    u=np.random.default_rng([seed,935]).random((1000,n))
    args=(6,4,a,u,seed,t,QJ_REF,calibrated_adult_survival(t,QJ_REF,TARGET_LIFETIME),int(t>0))
    old=original.core(*args)
    x=core(*args,0,0.,0.,0.,0.)
    assert x[0]==old[0] and x[4]==old[1]
print('24 original replays match')
