"""ABC-style Monte Carlo + sensitivity for the calendar-ritual toy.
Evidence targets (ASSUMED, from the user's framing and the Pinnacle Point / Blombos record; not fitted data):
 A1 intermittent: calendar held somewhere in 15-85% of years (coastal shellfish use recurs with gaps)
 A2 rare independent origins: 1-6 per 100,000 years ('a couple of independent rediscoveries')
 A3 loss and recovery: mean >=0.5 losses of the calendar anywhere per run ('maybe they lose it')
 A4 something is built on it: a deeper tier (level 3) reached in >=30% of worlds
Accepted = all four. Also reports sensitivity (Spearman rank) across all draws.
Model years are not calibrated to ka."""
import numpy as np, json, sys, os, multiprocessing as mp
from cal2 import run
def lhs(n,k,rng):
    return np.stack([(rng.permutation(n)+rng.random(n))/n for _ in range(k)],1)
SPEC=[('d1',1e-3,1e-2,'log'),('d2',1e-8,1e-5,'log'),('d3',1e-7,1e-4,'log'),('enc_rate',1e-3,5e-2,'log'),
 ('h_plain',5e-3,5e-2,'log'),('h_ratio',5e-3,0.3,'log'),('contact',3e-3,0.3,'log'),('p_plain',0.1,0.5,'lin'),
 ('p_enc_x',0,1,'lin'),('shock',5e-4,1e-2,'log'),('shock_w',3,25,'lin'),('build',1,10,'lin'),('coast',0.2,0.6,'lin'),('ritual',0,1,'lin')]
def scale(u):
    out={}
    for (n,lo,hi,sc),x in zip(SPEC,u):
        out[n]=float(np.exp(np.log(lo)+x*(np.log(hi)-np.log(lo)))) if sc=='log' else float(lo+x*(hi-lo))
    out['ritual']=out['ritual']>=0.5; out['shock_w']=int(round(out['shock_w']))
    return out
def job(a):
    i,p,S,Y=a
    o=run(S=S,Y=Y,coast=p['coast'],d=(p['d1'],p['d2'],p['d3']),enc_rate=p['enc_rate'],build=p['build'],
          h_plain=p['h_plain'],h_enc=p['h_plain']*p['h_ratio'],contact=p['contact'],p_plain=p['p_plain'],
          p_enc=p['p_plain']+p['p_enc_x']*(1-p['p_plain']),shock=p['shock'],shock_w=p['shock_w'],
          ritual=p['ritual'],seed=1000+i)
    o={k:(float(v) if v is not None else None) for k,v in o.items()}; o['origins100k']=o['origins']*1e5/Y
    o['A1']=bool(0.15<=o['any2']<=0.85); o['A2']=bool(1<=o['origins100k']<=6); o['A3']=bool(o['ext']>=0.5); o['A4']=bool(o['reach3']>=0.3)
    o['ok']=bool(o['A1'] and o['A2'] and o['A3'] and o['A4'])
    return dict(i=i,p=p,o=o)
def rank(x): return np.argsort(np.argsort(x)).astype(float)
def spear(a,b):
    a,b=rank(a),rank(b)
    if a.std()==0 or b.std()==0: return 0.0
    return float(np.corrcoef(a,b)[0,1])
if __name__=='__main__':
    N=int(sys.argv[1]); S=int(sys.argv[2]); Y=int(sys.argv[3]); W=int(sys.argv[4])
    rng=np.random.default_rng(7); U=lhs(N,len(SPEC),rng)
    done={}
    if os.path.exists('mc3.jsonl'):
        for l in open('mc3.jsonl'):
            r=json.loads(l); done[r['i']]=r
    todo=[(i,scale(U[i]),S,Y) for i in range(N) if i not in done]
    with mp.Pool(W) as pool, open('mc3.jsonl','a') as f:
        for r in pool.imap_unordered(job,todo):
            f.write(json.dumps(r)+'\n'); f.flush(); done[r['i']]=r
            if len(done)%20==0: print(len(done),'of',N,flush=True)
    R=[done[i] for i in sorted(done)]; n=len(R)
    L=['# Calendar-ritual toy: ABC Monte Carlo','%d draws, %d worlds each, %d years each'%(n,S,Y),'']
    for k in ('A1','A2','A3','A4','ok'): L.append('%s pass: %d/%d'%(k,sum(r['o'][k] for r in R),n))
    acc=[r for r in R if r['o']['ok']]
    L.append(''); L.append('Accepted %d of %d'%(len(acc),n))
    if acc:
        L.append('Ritual on: accepted %.2f vs all %.2f'%(np.mean([r['p']['ritual'] for r in acc]),np.mean([r['p']['ritual'] for r in R])))
        L.append(''); L.append('| param | median all | median accepted | 10-90% accepted |'); L.append('|---|---|---|---|')
        for nme,*_ in SPEC:
            a=[float(r['p'][nme]) for r in R]; b=[float(r['p'][nme]) for r in acc]
            L.append('| %s | %.4g | %.4g | %.3g - %.3g |'%(nme,np.median(a),np.median(b),np.percentile(b,10),np.percentile(b,90)))
    L.append(''); L.append('Spearman rho, parameter vs outcome, all draws (|rho|>~0.1 beyond noise)')
    outs=['any2','any3','origins100k','ext','reach3','coexist']
    L.append('| param | '+' | '.join(outs)+' |'); L.append('|---|'+'---|'*len(outs))
    for nme,*_ in SPEC:
        x=[float(r['p'][nme]) for r in R]
        L.append('| %s | '%nme+' | '.join('%.2f'%spear(x,[float(r['o'][o]) for r in R]) for o in outs)+' |')
    open('RESULTS_mc3.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
