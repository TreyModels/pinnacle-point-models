import grid as m,ledger,numpy as np
for s in range(2510000,2510010):
 for t in [0,5,10,15]:
  args=(6,4,2,np.random.default_rng([s,935]).random((1000,40)),s,10,m.QJ_REF,m.calibrated_adult_survival(10,m.QJ_REF,m.TARGET_LIFETIME),12.,0,10,t,1,0,0.,0.,0.,0.)
  np.testing.assert_array_equal(m.core(*args,100.,5)[:14],ledger.core(*args)[:14])
print('40 replays passed')
