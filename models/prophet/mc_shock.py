"""rev P15: abrupt multi-century inland shocks (Younger Dryas analogue; Heinrich-scale), coast unaffected.
Arms: inland only / shore without calendar / shore with calendar. Shellfish 3x (measured best case), shore camping costs 10% inland food.
Schedules (mean gap, duration): (1500,200) frequent short, (1500,1300) frequent long, (5000,1300) rare long; inland cut 30% or 50%; plus no shocks.
Teaching fidelity 5% (scarce knowledge) or 10% (common). Usage: python3 mc_shock.py SEEDS WORKERS"""
import numpy as np, json, sys, itertools, multiprocessing as mp, warnings
warnings.filterwarnings('ignore')
from prophet import run
ARMS={'inland_only':dict(noshore=True,possible=False),'shore_no_calendar':dict(possible=False),'shore_calendar':dict(possible=True)}
SCH=[('none',0,0,0.0)]+[('gap%d_dur%d_cut%d'%(R,D,int(c*100)),R,D,c) for (R,D) in ((1500,200),(1500,1300),(5000,1300)) for c in (0.3,0.5)]
KEYS=('pop_in_shock','pop_out','pop_min','refounds','proph_in_shock','proph_out','recovery','lost_after','shore_share')
def job(t):
    f0,sch,arm,seed=t; _,R,D,c=[x for x in SCH if x[0]==sch][0]
    o=run(s='3.0',f0=f0,secret=True,lore=True,lam=1.0,delta=0.02,residence=True,q_shore=0.10,a_in=0.25,
          shock_R=R,shock_D=D,shock_cut=c,seed=9900+seed,Y=6000,**ARMS[arm])
    return t,{k:o[k] for k in KEYS}
if __name__=='__main__':
    N=int(sys.argv[1]); W=int(sys.argv[2])
    jobs=list(itertools.product((0.05,0.1),[x[0] for x in SCH],ARMS,range(N)))
    R=[]
    with mp.Pool(W) as p:
        for k,(t,o) in enumerate(p.imap_unordered(job,jobs,chunksize=1)):
            R.append([list(t),o])
            if (k+1)%50==0: json.dump(R,open('p15_mc.json','w')); print('done',k+1,flush=True)
    json.dump(R,open('p15_mc.json','w'))
    def m(f0,sch,arm,key): return np.nanmean([o[key] for t,o in R if t[:3]==[f0,sch,arm]])
    L=['# Rev P15: inland shocks, %d seeds x 6000 years, shellfish 3x, shore camping costs 10%%'%N,'',
       '| teaching | shocks | arm | band size in shock | out of shock | lowest | band die-offs | bands with forecaster in shock | out of shock | yrs to forecaster after shock | lost >100 yrs after shock | weeks on shore |',
       '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for f0 in (0.05,0.1):
        for sch,_,_,_ in SCH:
            for arm in ARMS:
                L.append('| %s | %s | %s | '%(f0,sch,arm)+' | '.join('%.2f'%m(f0,sch,arm,k) for k in KEYS)+' |')
    txt='\n'.join(L); open('RESULTS_p15.md','w').write(txt+'\n'); print(txt)
