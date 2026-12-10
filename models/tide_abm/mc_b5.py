"""Rev B5b (the package, fixed) Monte Carlo. Same draws and seeds in five arms: full package; no windfall; short fixed
window (adult at 14); no graduation gate or markers; no bow. Predictions written before the run:
 P1 Removing the windfall shortens the window norm the band can afford and lowers the stack (surplus pays for the nest).
 P2 Removing the long window lowers the stack and frontier spread more than removing markers.
 P3 Markers raise the bow's survival on the frontier (they make specialist links reliable).
 P5 (added 17:55, before the run) Extra child death up to half of births (infanticide) does not reverse P1-P4;
    it is reported as its own rank correlation.
 P6 (added 18:40, before the rerun) Faster reconstruction from partial knowledge raises bow persistence and
    the stack, and shrinks the bow's cost to the main stack toward zero.
 P4 Across draws, juvenile learning years (window length x intensity) predict the stack better than band size
    (Henrich) or the per-skill cognitive cost (Hidalgo-style capacity). Rank correlations decide.
Model years not calibrated to ka."""
import numpy as np, json, sys, multiprocessing as mp
from tree5 import run
SPEC=[('N0',12,40,'int'),('W0',16,28,'int'),('inten',0.4,1.0,'lin'),('cost',1.0,6.0,'lin'),('enc',0.0,0.8,'lin'),
 ('kcog',0.0,0.1,'lin'),('loc',0.1,0.5,'lin'),('mk',0.0,1.0,'lin'),('yfrac',0.1,0.6,'lin'),('pbest',0.0,1.0,'lin'),
 ('loss',0.0,0.25,'lin'),('q',0.5,1.0,'lin'),('bow_eff',0.0,1.0,'lin'),('fr',0.6,0.95,'lin'),('p_bud',0.01,0.2,'log'),
 ('wf',0.2,1.0,'lin'),('mig',1e-3,0.05,'log'),('cm',0.0,0.5,'lin'),('recon',0.02,0.5,'log')]
ARMS={'full':{},'no_windfall':dict(windfall=False),'short_window':dict(wfix=True,W0=14),'no_gate':dict(gate=False),'no_bow':dict(bow=False)}
def draw(N,seed=71):
    rng=np.random.default_rng(seed); U=np.stack([(rng.permutation(N)+rng.random(N))/N for _ in SPEC],1); out=[]
    for u in U:
        p={}
        for (k,lo,hi,sc),x in zip(SPEC,u):
            p[k]=float(np.exp(np.log(lo)+x*(np.log(hi)-np.log(lo)))) if sc=='log' else lo+x*(hi-lo)
            if sc=='int': p[k]=int(round(p[k]))
        out.append(p)
    return out
def job(a):
    i,p,arm=a; q=dict(p); q.update(ARMS[arm]); return dict(i=i,arm=arm,p=p,o=run(seed=2100+i,Y=2000,**q))
def sp(a,b):
    a=np.argsort(np.argsort(a)); b=np.argsort(np.argsort(b)); return 0. if a.std()==0 or b.std()==0 else float(np.corrcoef(a,b)[0,1])
if __name__=='__main__':
    N=int(sys.argv[1]); W=int(sys.argv[2]); P=draw(N)
    with mp.Pool(W) as pool: R=pool.map(job,[(i,P[i],a) for i in range(N) for a in ARMS])
    json.dump(R,open('b5_mc.json','w'))
    by={a:{r['i']:r['o'] for r in R if r['arm']==a} for a in ARMS}; ids=sorted(by['full']); L=['# Rev B5b package, %d draws x 5 arms, 2000 years'%len(ids)]
    keys=['lev_coast','lev_inland','front_bands','farthest','bow_home_share','bow_front_share','W_coast','W_inland','skills_pp_coast']
    L.append('| outcome | full | '+' | '.join(a for a in ARMS if a!='full')+' |'); L.append('|---|---|'+'---|'*4)
    for k in keys:
        cells=['%.2f'%np.median([by['full'][i][k] for i in ids])]
        for a in ARMS:
            if a=='full': continue
            d=np.array([by[a][i][k]-by['full'][i][k] for i in ids]); se=d.std(ddof=1)/np.sqrt(len(d))
            cells.append('%+.2f [%+.2f,%+.2f]'%(d.mean(),d.mean()-1.96*se,d.mean()+1.96*se))
        L.append('| %s | '%k+' | '.join(cells)+' |')
    L.append(''); L.append('Cells: median in the full package; for each removal, mean change vs full [95% interval].')
    L.append(''); L.append('Spearman rho in the full package (|rho|>~%.2f beyond noise)'%(2/np.sqrt(len(ids))))
    juv=[(P[i]['W0']-12)*P[i]['inten'] for i in ids]
    L.append('juvenile learning years (window x intensity): coast stack %.2f, inland stack %.2f, frontier bands %.2f'%(sp(juv,[by['full'][i]['lev_coast'] for i in ids]),sp(juv,[by['full'][i]['lev_inland'] for i in ids]),sp(juv,[by['full'][i]['front_bands'] for i in ids])))
    L.append('| param | coast stack | inland stack | frontier bands | bow on frontier |'); L.append('|---|---|---|---|---|')
    for k,*_ in SPEC:
        x=[P[i][k] for i in ids]
        L.append('| %s | '%k+' | '.join('%.2f'%sp(x,[by['full'][i][c] for i in ids]) for c in ('lev_coast','lev_inland','front_bands','bow_front_share'))+' |')
    txt='\n'.join(L); open('RESULTS_b5.md','w').write(txt+'\n'); print(txt)
