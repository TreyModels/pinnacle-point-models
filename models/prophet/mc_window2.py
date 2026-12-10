"""rev P11: does a learnable tide calendar select for a longer teaching window (adolescence)?
Youths learn only inside the window (age 8 to 8+W). Costs that arise from it: youths 14+ still in the window work less
(c_lab x their share of the band, off the band's food), and women cannot bear children until the window ends (or 16).
Arms: fixed W = 6/10/14/20, or W evolving between bands (copy a more populous band's W every 25 yrs, mutation sd 1.5).
Each paired with a same-seed world where the hard tide pieces cannot be learned. Setting: secret rite, weak lore, mild deference.
Usage: python3 mc_window.py SEEDS WORKERS"""
import numpy as np, json, sys, itertools, multiprocessing as mp, warnings
warnings.filterwarnings('ignore')
from prophet import run
BASE=dict(secret=True,lore=True,lam=1.0,delta=0.02,Y=3000,zpd=True)
WINS=(6,10,14,20,'evolve')
def job(a):
    s,f0,c,w,poss,seed=a
    kw=dict(BASE,s=s,f0=f0,c_lab=c,possible=poss,seed=7000+seed)
    kw.update(dict(window=0,evolve=True) if w=='evolve' else dict(window=w))
    return a,run(**kw)
if __name__=='__main__':
    N=int(sys.argv[1]); W=int(sys.argv[2])
    jobs=list(itertools.product(('3.0','4.5'),(0.05,0.1),(0.3,),WINS,(True,False),range(N)))
    R=[]
    with mp.Pool(W) as p:
        for k,(a,o) in enumerate(p.imap_unordered(job,jobs,chunksize=2)):
            R.append([list(a),o])
            if (k+1)%100==0: json.dump(R,open('p12_mc.json','w')); print('done',k+1,flush=True)
    json.dump(R,open('p12_mc.json','w'))
    def get(s,f0,c,w,poss,key):
        return np.array([o[key] for a,o in sorted(R,key=lambda r:r[0][5]) if a[:5]==[s,f0,c,w,poss]])
    L=['# Rev P12: window + lifelong ZPD learning (prerequisites, adult rate set by own window, teachers take 3 learners a year), %d seeds, 3000 years'%N,'',
       '## Evolved window (years of learning after age 8): calendar learnable vs not, same seeds','',
       '| ratio | copy fidelity | youth labour cost | W learnable | W not learnable | difference [95%] | prophet years | band size learnable / not |','|---|---|---|---|---|---|---|---|']
    for s in ('3.0','4.5'):
        for f0 in (0.05,0.1):
            for c in (0.3,):
                a=get(s,f0,c,'evolve',True,'W_end'); b=get(s,f0,c,'evolve',False,'W_end'); d=a-b; se=d.std(ddof=1)/np.sqrt(len(d))
                L.append('| %s | %s | %s | %.1f | %.1f | %+.1f [%+.1f,%+.1f] | %.2f | %.1f / %.1f |'%(s,f0,c,a.mean(),b.mean(),d.mean(),d.mean()-1.96*se,d.mean()+1.96*se,
                    get(s,f0,c,'evolve',True,'prophet_share').mean(),get(s,f0,c,'evolve',True,'pop').mean(),get(s,f0,c,'evolve',False,'pop').mean()))
    L+=['','## Fixed windows: band size and forecasting (calendar learnable; band size gain vs not learnable)','',
        '| ratio | copy fidelity | youth labour cost | W | band size | size gain vs no calendar | prophet years | office tenure | wrong leader | food gain |','|---|---|---|---|---|---|---|---|---|---|']
    for s in ('3.0','4.5'):
        for f0 in (0.05,0.1):
            for c in (0.3,):
                for w in (6,10,14,20):
                    pp=get(s,f0,c,w,True,'pop'); pn=get(s,f0,c,w,False,'pop')
                    L.append('| %s | %s | %s | %d | %.1f | %+.2f | %.2f | %.1f | %.2f | %+.3f |'%(s,f0,c,w,pp.mean(),(pp-pn).mean(),get(s,f0,c,w,True,'prophet_share').mean(),
                        get(s,f0,c,w,True,'office_tenure').mean(),get(s,f0,c,w,True,'stuck').mean(),(get(s,f0,c,w,True,'gain')-get(s,f0,c,w,False,'gain')).mean()))
    txt='\n'.join(L); open('RESULTS_p12.md','w').write(txt+'\n'); print(txt)
