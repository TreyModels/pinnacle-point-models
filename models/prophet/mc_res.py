"""rev P13: where do bands live? Weekly camp choice (shore vs 1 h inland) with real tides, knowledge-dependent expectations.
Sweep: shellfish ratio, inland cost of camping on the shore (q), seasonality of inland food (a); calendar learnable vs not (same seeds).
Usage: python3 mc_res.py SEEDS WORKERS"""
import numpy as np, json, sys, itertools, multiprocessing as mp, warnings
warnings.filterwarnings('ignore')
from prophet import run
QS=(0.0,0.05,0.1,0.15,0.2,0.3); AS=(0.0,0.25)
def job(t):
    s,q,a,poss,sd=t
    return t,run(s=s,f0=0.1,secret=True,lore=True,lam=1.0,delta=0.02,residence=True,q_shore=q,a_in=a,possible=poss,seed=9000+sd,Y=1500)
if __name__=='__main__':
    N=int(sys.argv[1]); W=int(sys.argv[2])
    jobs=list(itertools.product(('3.0','4.5'),QS,AS,(True,False),range(N)))
    R=[]
    with mp.Pool(W) as p:
        for k,(t,o) in enumerate(p.imap_unordered(job,jobs,chunksize=2)):
            R.append([list(t),o])
            if (k+1)%100==0: json.dump(R,open('p13_mc.json','w')); print('done',k+1,flush=True)
    json.dump(R,open('p13_mc.json','w'))
    def m(s,q,a,poss,key): return np.mean([o[key] for t,o in R if t[:4]==[s,q,a,poss]])
    L=['# Rev P13: residence choice, %d seeds, 1500 years, good teaching (5%%->10%% fidelity), secret rite + weak lore + mild deference'%N,'',
       'q = share of inland food lost while camped on the shore; a = seasonality of inland food (peak late winter).','',
       '| ratio | q | a | calendar | weeks on shore | moves/yr | shore at spring | shore at neap | shore summer | shore winter | band size | food gain | prophet years |',
       '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for s in ('3.0','4.5'):
        for q in QS:
            for a in AS:
                for poss in (True,False):
                    L.append('| %s | %.2f | %.2f | %s | '%(s,q,a,'learnable' if poss else 'not')+' | '.join('%.2f'%m(s,q,a,poss,k) for k in
                        ('shore_share','moves_per_year','shore_spring','shore_neap','shore_summer','shore_winter','pop','gain','prophet_share'))+' |')
    txt='\n'.join(L); open('RESULTS_p13.md','w').write(txt+'\n'); print(txt)
