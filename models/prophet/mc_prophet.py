"""rev P10: Monte Carlo sweep of the prophet model over every assumed parameter (Latin hypercube), each draw paired
with a same-seed world where the hard tide pieces cannot be learned. Reports regimes and Spearman sensitivity.
Usage: python3 mc_prophet.py N_DRAWS WORKERS"""
import numpy as np, json, sys, multiprocessing as mp, warnings
warnings.filterwarnings('ignore')
from prophet import run

SPEC=[('s','cat',('3.0','4.5')),('f0','log',(0.02,0.2)),('rr','log',(0.0002,0.005)),('lore','cat',(False,True)),
      ('lam','lin',(0.0,6.0)),('lore_decay','lin',(0.95,0.995)),('mix','lin',(0.0,0.2)),('delta','lin',(0.0,0.08)),
      ('secret','cat',(False,True)),('ritual','cat',(False,True)),('tribute','lin',(0.0,0.5)),('n_init','cat',(1,2,3)),
      ('beta','lin',(10.0,80.0)),('noise','log',(0.003,0.03))]

def draws(n,seed=7):
    rng=np.random.default_rng(seed); out=[dict() for _ in range(n)]
    for name,kind,a in SPEC:
        u=(rng.permutation(n)+rng.random(n))/n
        for i in range(n):
            if kind=='cat': v=a[min(int(u[i]*len(a)),len(a)-1)]
            elif kind=='lin': v=a[0]+u[i]*(a[1]-a[0])
            else: v=float(np.exp(np.log(a[0])+u[i]*(np.log(a[1])-np.log(a[0]))))
            out[i][name]=v
    return out

def job(t):
    i,p=t; q=dict(p); rr=q.pop('rr'); q['r']=(0.02,0.03,rr,rr)
    o=run(seed=5000+i,Y=2000,**q); c=run(seed=5000+i,Y=2000,possible=False,**q)
    o['pop_gain']=o['pop']-c['pop']; o['food_gain']=o['gain']-c['gain']
    return i,o

def ranks(x):
    x=np.asarray(x,float); r=np.empty(len(x)); r[np.argsort(x,kind='mergesort')]=np.arange(len(x)); return r
def spearman(a,b):
    m=~(np.isnan(a)|np.isnan(b))
    if m.sum()<10: return np.nan
    return float(np.corrcoef(ranks(a[m]),ranks(b[m]))[0,1])

if __name__=='__main__':
    N=int(sys.argv[1]); W=int(sys.argv[2]); P=draws(N)
    R=[]
    with mp.Pool(W) as pool:
        for k,(i,o) in enumerate(pool.imap_unordered(job,list(enumerate(P)),chunksize=2)):
            R.append([i,P[i],o])
            if (k+1)%100==0:
                json.dump(R,open('p10_mc.json','w')); print('done',k+1,flush=True)
    json.dump(R,open('p10_mc.json','w'))
    O=[r[2] for r in R]; Q=[r[1] for r in R]
    def col(k,src=O): return np.array([float(x[k]) if x[k] is not None else np.nan for x in src],float)
    ps,ot,te,st,fh,gn=col('prophet_share'),col('office_tenure'),col('tenure'),col('stuck'),col('full_holders'),col('food_gain')
    lb,nb=col('leader_birth'),col('nonleader_birth')
    reg={'no forecasting (prophet <5% of years)':ps<0.05,
         'lone prophet (5-30% of years, prophet lasts >8 yrs)':(ps>=0.05)&(ps<0.3)&(te>8),
         'lasting office (>50% of years, office >12 yrs, wrong leader <10%)':(ps>0.5)&(ot>12)&(st<0.1),
         'common lore (>20% of adults know it all, office <6 yrs)':(fh>0.2)&(ot<6),
         'entrenched (wrong leader >20% of years when a forecaster exists)':st>0.2}
    L=['# Rev P10: prophet model Monte Carlo, %d draws x 2000 years (paired with same-seed no-forecasting worlds)'%len(R),'',
       '## Regimes (share of draws; a draw can fall in more than one or none)','']
    for k,m in reg.items(): L.append('- %s: %.1f%% (median band food gain %.3f)'%(k,100*m.mean(),np.nanmedian(gn[m]) if m.any() else np.nan))
    L+=['','Leader vs other women births per year (median ratio over draws with leaders): %.2f'%np.nanmedian(lb/nb),'',
        '## Spearman correlation of each outcome with each assumption','']
    outs=['prophet_share','office_tenure','tenure','succ_student','stuck','full_holders','food_gain','pop_gain','origins']
    L.append('| assumption | '+' | '.join(outs)+' |'); L.append('|---|'+'---|'*len(outs))
    for name,kind,a in SPEC:
        x=np.array([float(q[name]=='4.5') if name=='s' else float(q[name]) for q in Q])
        L.append('| %s | '%name+' | '.join('%+.2f'%spearman(x,col(o)) for o in outs)+' |')
    txt='\n'.join(L); open('RESULTS_p10.md','w').write(txt+'\n'); print(txt)
