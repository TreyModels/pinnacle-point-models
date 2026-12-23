import csv,time,sys,os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import controls_runner as run
SRC=Path(__file__).resolve().parents[1]/'inputs'
OUT=Path(__file__).resolve().parent
os.environ['NUMBA_NUM_THREADS']='1'
def read(name):
 with (SRC/name).open() as f:return list(csv.DictReader(f))
def canon(row):
 return (row['benchmark'],int(row['N']),row['scaffold'],int(row['dwell']),float(row['rho']),int(row['cost']),row['life'])
def save(name,rows):
 with (OUT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def main():
 start=time.time();cfg=list(run.configs());orig=read('worlds.csv');rates={canon(x):float(x['adult_year_grant']) for x in read('calibration_rates.csv')}
 base={(canon(x),int(x['seed'])):x for x in orig if x['tau']=='10' and x['arm']=='0'}
 # Exact checks spanning A/B, both scaffolds, and all three cost regimes.
 checks=[]
 for c in cfg:
  if c['life']=='constant' and c['N']==25 and (c['benchmark']=='A' or (c['dwell']==1 and c['rho']==.5)):
   x=run.world((c,102001,10,0,0.));o=base[(run.key(c),102001)]
   fields=('late','persist','adult_late','granted','used','cohort_grants','cohort_used','support','denied','slots_spent')
   checks.append({'config':str(run.key(c)),'matches':all(float(x[k])==float(o[k]) for k in fields)})
 save('baseline_checks.csv',checks)
 assert all(x['matches'] for x in checks),checks
 tasks=[(c,s,10,arm,rates[run.key(c)] if arm==1 else 0.) for c in cfg for arm in (1,2) for s in range(102001,102051)]
 results=[]
 with ProcessPoolExecutor(max_workers=2) as pool:
  for i,x in enumerate(pool.map(run.world,tasks,chunksize=4),1):
   results.append(x)
   if i%500==0: print(i,'/',len(tasks),'seconds',round(time.time()-start,1),flush=True)
 save('adult_worlds.csv',results)
 rng=np.random.default_rng(20261223);res=[]
 for c in cfg:
  k=run.key(c); ys=[base[(k,s)] for s in range(102001,102051)]
  for arm in (1,2):
   aa=[x for x in results if run.key(x)==k and x['arm']==arm];aa.sort(key=lambda x:x['seed']);assert len(aa)==50
   out={**c,'arm':arm,'n':50}
   for field in ('late','persist','adult_late'):
    y=np.array([float(x[field]) for x in ys]);a=np.array([x[field] for x in aa]);d=y-a
    boot=d[rng.integers(0,50,(5000,50))].mean(axis=1)
    out.update({f'youth_{field}':y.mean(),f'adult_{field}':a.mean(),f'diff_{field}':d.mean(),f'{field}_lo':np.quantile(boot,.025),f'{field}_hi':np.quantile(boot,.975)})
   for field in ('granted','used','cohort_grants','cohort_used'):
    den='cohort_births' if field.startswith('cohort') else 'births'
    out['youth_'+field+'_per_birth']=sum(float(x[field]) for x in ys)/max(1,sum(float(x[den]) for x in ys))
    out['adult_'+field+'_per_birth']=sum(x[field] for x in aa)/max(1,sum(x[den] for x in aa))
   out['adult_support']=sum(x['support'] for x in aa);out['adult_denied']=sum(x['denied'] for x in aa)
   res.append(out)
 save('contrasts.csv',res)
 (OUT/'timing.txt').write_text(f'Elapsed seconds: {time.time()-start:.1f}\nWorlds: {len(results)}\n')
 print('done',time.time()-start,flush=True)
if __name__=='__main__':main()
