"""rev P14: coast vs staying inland (hunting, scavenging, plants only). Inland food scaled by I (glacial poverty) with yearly
shared shocks (sd). Arms: inland only (never use the shore); shore usable, calendar not learnable; shore usable, calendar learnable.
Weekly camp choice, inland cost of shore camping q=0.10, seasonal inland food a=0.25. Usage: python3 mc_inland.py SEEDS WORKERS"""
import numpy as np, json, sys, itertools, multiprocessing as mp, warnings
warnings.filterwarnings('ignore')
from prophet import run
ARMS={'inland_only':dict(noshore=True,possible=False),'shore_no_calendar':dict(possible=False),'shore_calendar':dict(possible=True)}
IS=(0.7,0.85,1.0); SDS=(0.0,0.2)
def job(t):
    s,I,sd,arm,seed=t
    o=run(s=s,f0=0.1,secret=True,lore=True,lam=1.0,delta=0.02,residence=True,q_shore=0.10,a_in=0.25,I_in=I,sd_in=sd,seed=9500+seed,Y=1500,**ARMS[arm])
    return t,o
if __name__=='__main__':
    N=int(sys.argv[1]); W=int(sys.argv[2])
    jobs=list(itertools.product(('1.5','3.0'),IS,SDS,ARMS,range(N)))
    R=[]
    with mp.Pool(W) as p:
        for k,(t,o) in enumerate(p.imap_unordered(job,jobs,chunksize=2)):
            R.append([list(t),o])
            if (k+1)%100==0: json.dump(R,open('p14_mc.json','w')); print('done',k+1,flush=True)
    json.dump(R,open('p14_mc.json','w'))
    def v(s,I,sd,arm,key): return np.array([o[key] for t,o in sorted(R,key=lambda r:r[0][4]) if t[:4]==[s,I,sd,arm]])
    L=['# Rev P14: coast vs inland-only, %d seeds, 1500 years (shore camping costs 10%% of inland food; inland food seasonal)'%N,'',
       'I = inland richness (1 = normal, 0.7 = poor glacial inland); sd = year-to-year inland shock. Band size; difference vs inland only [95%].','',
       '| shellfish ratio | I | sd | inland only | shore, no calendar | shore + calendar | calendar vs no calendar | weeks on shore (cal) | spring/neap shore (cal) |','|---|---|---|---|---|---|---|---|---|']
    def ci(d): se=d.std(ddof=1)/np.sqrt(len(d)); return '%+.2f [%+.2f,%+.2f]'%(d.mean(),d.mean()-1.96*se,d.mean()+1.96*se)
    for s in ('1.5','3.0'):
        for I in IS:
            for sd in SDS:
                a,b,c=(v(s,I,sd,x,'pop') for x in ARMS)
                L.append('| %s | %.2f | %.1f | %.1f | %.1f (%s) | %.1f (%s) | %s | %.2f | %.2f / %.2f |'%(s,I,sd,a.mean(),b.mean(),ci(b-a),c.mean(),ci(c-a),ci(c-b),
                    v(s,I,sd,'shore_calendar','shore_share').mean(),v(s,I,sd,'shore_calendar','shore_spring').mean(),v(s,I,sd,'shore_calendar','shore_neap').mean()))
    txt='\n'.join(L); open('RESULTS_p14.md','w').write(txt+'\n'); print(txt)
