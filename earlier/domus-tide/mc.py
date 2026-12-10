"""Monte Carlo + sensitivity for tide.py. Each draw runs twice with the SAME seed: ritual possible / impossible.
Predictions written before the run:
 P1 (physics, computed before any agent run): only moon+time frames beat inland foraging, so efficiency
    should track the share holding a moon+time tide map.
 P2 (revised 8 Dec, ritual = mnemonic, before this run) Ritual's sign is not assumed. Expect the paired effect
    on tide-map persistence >0 when mnemonic strength (rho) is high and cost (c) low, and ritual to spread mainly
    where a tide map exists to remember; where memory is already good (lam high) it should add little.
 P3 Tide-map persistence rises with copying fidelity (phi), teaching depth (w) and memory (lam).
 P4 More than one independent origin of the tide map is commoner at low migration.
Post-hoc 'fits the story' check (not used to tune): map held widely (>25% of coastal adults) in 10-90% of
records, lost at least once, and found independently at least twice. Everything else exploratory."""
import numpy as np, json, sys, os, multiprocessing as mp
from tide import run
SPEC=[('mu',1e-3,3e-2,'log'),('Ttrial',2,8,'int'),('lam',0.5,0.95,'lin'),('phi',0.6,1.0,'lin'),('w',0.0,1.0,'lin'),
 ('beta',0.0,20.0,'lin'),('v',0.0,1.0,'lin'),('mig',1e-3,0.1,'log'),('N',10,40,'int'),('coast',0.2,0.6,'lin'),
 ('r_in',0.15,0.35,'lin'),('thr',-0.95,-0.5,'lin'),('slh',6.0,12.0,'lin'),('rho',0.0,1.0,'lin'),('c',0.0,0.3,'lin'),
('mur',1e-4,1e-2,'log')]
def draw(N,seed=11):
    rng=np.random.default_rng(seed); U=np.stack([(rng.permutation(N)+rng.random(N))/N for _ in SPEC],1); out=[]
    for u in U:
        p={}
        for (k,lo,hi,sc),x in zip(SPEC,u):
            p[k]=float(np.exp(np.log(lo)+x*(np.log(hi)-np.log(lo)))) if sc=='log' else lo+x*(hi-lo)
            if sc=='int': p[k]=int(round(p[k]))
        out.append(p)
    return out
def job(a):
    i,p,rit,Y=a
    o=run(seed=5000+i,Y=Y,ritual=rit,**p); o['fv']={k:float(v) for k,v in o['fv'].items()}
    return dict(i=i,ritual=rit,p=p,o=o)
def sp(a,b):
    a=np.argsort(np.argsort(a)); b=np.argsort(np.argsort(b))
    return 0.0 if a.std()==0 or b.std()==0 else float(np.corrcoef(a,b)[0,1])
def analyze(R,Y):
    on={r['i']:r for r in R if r['ritual']}; off={r['i']:r for r in R if not r['ritual']}
    ids=sorted(set(on)&set(off)); n=len(ids)
    L=['# Tide-knowledge ABM: Monte Carlo (rev T2b, ritual as mnemonic, one draw per belief)','%d paired draws (ritual possible / impossible, same seed), %d years each'%(n,Y),'']
    fv=on[ids[0]]['o']['fv']; L+=['Physics check, default world (share of visits paying, perfect knowledge; inland = r_in):',
        ', '.join('%s %.2f'%(k,v) for k,v in fv.items()),'']
    outs=['map','moon','time','season','eff','held_map','coll_map','deep_origins','deep_losses','ritual']
    def tab(rows,lab):
        L.append('| outcome ('+lab+') | p10 | median | p90 |'); L.append('|---|---|---|---|')
        for o in outs:
            x=np.array([rows[i]['o'][o] for i in ids],float)
            L.append('| %s | %.3g | %.3g | %.3g |'%(o,*np.percentile(x,[10,50,90])))
        L.append('')
    tab(off,'ritual impossible'); tab(on,'ritual possible')
    L.append('## Paired ritual effect (possible minus impossible)')
    for o in ('map','eff','held_map','deep_origins','deep_losses'):
        d=np.array([on[i]['o'][o]-off[i]['o'][o] for i in ids],float); se=d.std(ddof=1)/np.sqrt(n)
        L.append('- %s: mean %+.4f [%+.4f, %+.4f]; better in %d/%d draws, worse in %d'%(o,d.mean(),d.mean()-1.96*se,d.mean()+1.96*se,(d>1e-9).sum(),n,(d<-1e-9).sum()))
    L.append('- ritual share reached (possible runs): median %.3f, >0.5 in %d/%d'%(np.median([on[i]['o']['ritual'] for i in ids]),sum(on[i]['o']['ritual']>0.5 for i in ids),n))
    L.append('')
    dmap=[on[i]['o']['map']-off[i]['o']['map'] for i in ids]
    L.append('## Sensitivity: Spearman rho, parameter vs outcome (ritual impossible runs; last column = paired ritual effect on map)')
    cols=['map','eff','held_map','coll_map','deep_origins','deep_losses']
    L.append('| param | '+' | '.join(cols)+' | ritual dMap |'); L.append('|---|'+'---|'*(len(cols)+1))
    for k,*_ in SPEC:
        x=[on[i]['p'][k] for i in ids]
        L.append('| %s | '%k+' | '.join('%.2f'%sp(x,[off[i]['o'][c] for i in ids]) for c in cols)+' | %.2f |'%sp(x,dmap))
    L.append(''); L.append('|rho| above ~%.2f is beyond noise for n=%d.'%(2/np.sqrt(n),n))
    for lab,rows in (('ritual impossible',off),('ritual possible',on)):
        ok=[i for i in ids if 0.1<=rows[i]['o']['held_map']<=0.9 and rows[i]['o']['deep_losses']+rows[i]['o']['coll_map']>=1 and rows[i]['o']['deep_origins']>=2]
        L.append('Post-hoc story check (%s): %d/%d draws fit'%(lab,len(ok),n))
    return '\n'.join(L)+'\n'
if __name__=='__main__':
    N=int(sys.argv[1]); Y=int(sys.argv[2]); W=int(sys.argv[3])
    P=draw(N); done=set(); R=[]
    if os.path.exists('mc.jsonl'):
        for l in open('mc.jsonl'): r=json.loads(l); R.append(r); done.add((r['i'],r['ritual']))
    todo=[(i,P[i],rit,Y) for i in range(N) for rit in (False,True) if (i,rit) not in done]
    with mp.Pool(W) as pool, open('mc.jsonl','a') as f:
        for r in pool.imap_unordered(job,todo):
            f.write(json.dumps(r)+'\n'); f.flush(); R.append(r)
            if len(R)%10==0: print(len(R),'of',2*N,flush=True)
    txt=analyze(R,Y); open('RESULTS_tideMC.md','w').write(txt); print(txt)
