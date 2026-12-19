import numpy as np
from analyze import records, save_rows, OUT
from collections import defaultdict
import json
rng=np.random.default_rng(89210)
def compare(a,b,metric,label):
 x={r['params']['seed']:r['result'][metric] for r in a}; y={r['params']['seed']:r['result'][metric] for r in b};ks=sorted(x.keys()&y.keys());d=np.array([float(y[k])-float(x[k]) for k in ks]);n=len(d)
 if not n:return None
 lo,hi=np.quantile(d[rng.integers(n,size=(2000,n))].mean(axis=1),[.025,.975]);return dict(label=label,metric=metric,n=n,reference=float(np.mean([x[k] for k in ks])),treatment=float(np.mean([y[k] for k in ks])),delta=float(d.mean()),low=float(lo),high=float(hi))
r=records('rotate');n=records('nested_residence');c=records('controls');social=records('social');h=records('hysteresis');out=[]
for de in [.05,.25]:
 for rho in [.05,.5]:
  get=lambda rows,**kw:[z for z in rows if z['params']['decay']==de and z['params']['rho']==rho and all(z['params'].get(k)==v for k,v in kw.items())]
  for d in [1,10,80]:
   ref=get(c,sites=1,dwell=1);test=get(r,dwell=d);out.append(compare(ref,test,'late_fraction',f'rotate {d} fixed δ={de} ρ={rho}'))
  for d in [1,10]:
   ref=get(n,sites=1,dwell=d);test=get(n,sites=12,dwell=d);out.append(compare(ref,test,'late_level',f'nested 12 sites dwell={d} δ={de} ρ={rho}'))
  for field in ['late_fraction','arrival','occupied']:
   out.append(compare(get(r,dwell=1),get(r,dwell=10),field,f'rotation 1→10 δ={de} ρ={rho}'))
for rho in [.05,.5]:
 for mode in range(4):
  sub=[z for z in social if z['params']['sites']==12 and z['params']['dwell']==1 and z['params']['rho']==rho and z['params']['portability']==0 and z['params']['clear']]
  a=[z for z in sub if z['params']['p_contact']==0];b=[z for z in sub if z['params']['p_contact']==1 and z['params']['mode']==mode];out.append(compare(a,b,'late_fraction',f'social {mode} vs baseline rho={rho}'))
# Source ceiling means, reserve fixed source summary as machine-readable data
src=[json.loads(l) for l in (OUT/'source_cap.jsonl').open()];summ=[]
for cap in [10,20,40,80,160]:
 for s in [.5,.8]:
  z=[r for r in src if r['params']['Kmax']==cap and r['params']['s']==s]
  if z:summ.append(dict(cap=cap,s=s,n=len(z),late200=np.mean([r['result']['kh_late'] for r in z]),max_top=np.mean([r['result']['ktop_max'] for r in z])))
save_rows(summ,OUT/'source_cap_cells.csv');save_rows([z for z in out if z],OUT/'paired_contrasts.csv')
print('contrasts',len(out))
