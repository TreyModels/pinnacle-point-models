from pathlib import Path
s=Path('costcore.py').read_text()
def edit(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
edit('regime: int, limit','regime: int, mortality_age, bonus_on, profile, limit')
edit('age = np.full(N, tau, np.int64)','''age = np.full(N, 10, np.int64)
    if profile:
        for i in range(N):
            j = i%M if profile==1 else (0 if i==0 else 1+(i-1)%(M-1))
            held[i]=1<<j
            if arch!=0: assigned[i]=j''')
edit('if age[i]>=tau:', 'if age[i]>=10:')
edit('q = qj if age[i] < tau','q = qj if age[i] < mortality_age')
edit('bonus = A if (support[i]', 'bonus = A if (bonus_on and support[i]')
Path('expanded.py').write_text(s)
import expanded as m, numpy as np,csv,costcore
from concurrent.futures import ThreadPoolExecutor
def job(args):
 n,seed=args
 u=np.random.default_rng([seed,935]).random((1000,n))
 out=[]
 for arm in 'ABCDE':
  tau=10 if arm in 'CDE' else 0
  mort=0 if arm=='A' else 10
  for cap in [-1,0,1,6]:
   args0=(6,4,2 if cap<0 else 0,u,seed,tau,m.QJ_REF,m.calibrated_adult_survival(mort,m.QJ_REF,m.TARGET_LIFETIME),int(arm=='E'))
   tail=(max(0,cap),0.,0.,0.,0.)
   for prof in [0,1,2]:
    v=m.core(*args0,mort,arm in 'DE',prof,*tail)
    if prof==0 and arm in 'ADE' and seed==2312700:
     base=costcore.core(*args0,*tail)
     ix=[1,5,9] if arm=='A' else [1,3,5,7,9,11]
     assert np.array_equal(v[ix],base[ix])
    assert v[7]<=v[5]<=v[9]<=v[1] and v[7]<=v[11]<=v[3]<=v[1]
    out.append([n,seed,arm,cap,prof,*v[[1,3,5,7,9,11]]])
 return out
if __name__=='__main__':
 import multiprocessing as mp
 job((25,2312700))
 with open('runs.csv','w') as f,mp.get_context('fork').Pool(3) as pool:
  w=csv.writer(f);w.writerow('N seed arm cap founders available age10_available continuity age10_continuity late age10_late'.split())
  for rows in pool.imap(job,[(n,i) for n in (40,25) for i in range(2312700,2312900)]):w.writerows(rows);f.flush()
