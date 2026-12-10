"""Rev P5: beach cast nets imputed (invisible to archaeology: fibre + stones, easy skill). Package model paid earned food.
Arms vs none: shellfish only at published ratio (live, shore); cast nets at 1.0/1.25/1.5/2.0 x inland plants at the shore; 1.25 and 1.5 at 30 min.
Prediction before running: nets at ~1x (lake-calibrated) do nothing; at 1.5x+ they act like the old windfall (stack up mainly via band size)."""
import numpy as np, json, sys, multiprocessing as mp
from tree6 import run
from mc_b5 import draw
SER=json.load(open('series.json')); S2=json.load(open('series2.json'))
ARMS={'none':dict(earned=[0.0],hungry=[0.0])}
for k in ('s3.00_d0.0_live','s4.50_d0.0_live','s4.50_d1.0_live','s4.50_d1.0_yesterday','s4.50_d1.0_learned','s4.50_d1.0_perfect'): ARMS[k]=S2[k]
def kw(a):
    v=ARMS[a]; return dict(v) if 'earned' in v else dict(earned=v['year_gain'],hungry=v['hungry'])
def job(t):
    i,p,a=t; q=dict(p); q.update(kw(a)); q.update(bow=False,k_int=0.5)
    return dict(i=i,arm=a,o=run(seed=2100+i,Y=1500,**q))
if __name__=='__main__':
    N=int(sys.argv[1]); W=int(sys.argv[2]); P=draw(N)
    with mp.Pool(W) as pool: R=pool.map(job,[(i,P[i],a) for i in range(N) for a in ARMS])
    json.dump(R,open('p6_mc.json','w'))
    by={a:{r['i']:r['o'] for r in R if r['arm']==a} for a in ARMS}; ids=sorted(by['none'])
    keys=['lev_coast','lev_inland','pop_coast','perform_coast','skills_pp_coast']
    L=['# Rev P6: Cape shellfish return corrected (1.5-4.5x), no nets, %d draws, 1500 years'%len(ids),'','| arm | '+' | '.join(keys)+' |','|---|'+'---|'*len(keys)]
    for a in ARMS:
        cells=[]
        for k in keys:
            d=np.array([by[a][i][k]-by['none'][i][k] for i in ids]); se=d.std(ddof=1)/np.sqrt(len(d))
            cells.append('%.2f (%+.2f [%+.2f,%+.2f])'%(np.median([by[a][i][k] for i in ids]),d.mean(),d.mean()-1.96*se,d.mean()+1.96*se))
        L.append('| %s | '%a+' | '.join(cells)+' |')
    L+=['','Cells: median; in brackets mean difference from no coastal food, same draw and seed [95% interval].']
    txt='\n'.join(L); open('RESULTS_p6.md','w').write(txt+'\n'); print(txt)
