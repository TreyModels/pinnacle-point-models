"""Monte Carlo for econ.py (rev T3). Each draw runs twice with the same seed: game mostly at dawn/dusk
(scheduled hunters must learn season AND hour) vs game at any hour (season alone suffices). Season-only
hunting beats foraging in both worlds. Predictions written before the run:
 Q1 With dawn/dusk game, inland bands come to hold season+hour schedules; with any-hour game they do not.
 Q2 (the stepping stone) The coastal tide map (moon+hour) is held more, and first reached sooner, in the
    dawn/dusk world, because a scheduled hunter is one cue away from it. If not, schedule-thinking from
    hunting does not carry over to the shore in this model.
 Q3 Where the tide map is held, coastal pay exceeds inland pay and inequality within coastal bands is
    higher than within inland bands.
Everything else exploratory. Model years are not calibrated to ka."""
import numpy as np, json, sys, os, multiprocessing as mp
from econ import run
from mc import draw, sp, SPEC as SPEC0
SPEC=SPEC0+[('p_hunt',0.6,1.0,'lin')]
import mc; mc.SPEC=SPEC
def job(a):
    i,p,dd,Y=a
    o=run(seed=7000+i,Y=Y,dawn_dusk=dd,**p)
    return dict(i=i,dd=dd,p=p,o=o)
def analyze(R,Y):
    on={r['i']:r for r in R if r['dd']}; off={r['i']:r for r in R if not r['dd']}
    ids=sorted(set(on)&set(off)); n=len(ids)
    L=['# Three economies (rev T3): Monte Carlo','%d paired draws (game at dawn/dusk vs any hour, same seed), %d years each'%(n,Y),'']
    outs=['tide_coast','sched_inland','sched_coast','pay_coast','pay_inland','gini_coast','gini_inland','shellshare_coast','held_tide','tide_origins','tide_losses','ritual']
    for lab,rows in (('game at any hour',off),('game at dawn/dusk',on)):
        L+=['| outcome ('+lab+') | p10 | median | p90 |','|---|---|---|---|']
        for o in outs:
            x=np.array([rows[i]['o'][o] for i in ids],float); L.append('| %s | %.3g | %.3g | %.3g |'%(o,*np.percentile(x,[10,50,90])))
        L.append('')
    L.append('## Paired effect of dawn/dusk game (dawn/dusk minus any hour)')
    for o in ('sched_inland','tide_coast','held_tide','tide_origins','pay_coast','gini_coast'):
        d=np.array([on[i]['o'][o]-off[i]['o'][o] for i in ids],float); se=d.std(ddof=1)/np.sqrt(n)
        L.append('- %s: mean %+.4f [%+.4f, %+.4f]; higher in %d/%d, lower in %d'%(o,d.mean(),d.mean()-1.96*se,d.mean()+1.96*se,(d>1e-9).sum(),n,(d<-1e-9).sum()))
    f1=[on[i]['o']['first'].get('tide_coast') for i in ids]; f0=[off[i]['o']['first'].get('tide_coast') for i in ids]
    L.append('- tide map reached 10%% of coastal adults: dawn/dusk %d/%d worlds (median year %s), any hour %d/%d (median year %s)'%(
        sum(x is not None for x in f1),n,np.median([x for x in f1 if x is not None]) if any(x is not None for x in f1) else '-',
        sum(x is not None for x in f0),n,np.median([x for x in f0 if x is not None]) if any(x is not None for x in f0) else '-'))
    L.append('')
    held=[i for i in ids if on[i]['o']['tide_coast']>0.25]
    if held:
        L.append('Q3, dawn/dusk worlds where the tide map is held (>25%%): %d. Coast pay > inland pay in %d; coastal inequality > inland in %d.'%(
            len(held),sum(on[i]['o']['pay_coast']>on[i]['o']['pay_inland'] for i in held),sum(on[i]['o']['gini_coast']>on[i]['o']['gini_inland'] for i in held)))
    L.append(''); L.append('## Sensitivity (dawn/dusk worlds): Spearman rho')
    cols=['tide_coast','sched_inland','held_tide','pay_coast','gini_coast']
    L.append('| param | '+' | '.join(cols)+' |'); L.append('|---|'+'---|'*len(cols))
    for k,*_ in SPEC:
        x=[on[i]['p'][k] for i in ids]
        L.append('| %s | '%k+' | '.join('%.2f'%sp(x,[on[i]['o'][c] for i in ids]) for c in cols)+' |')
    L.append(''); L.append('|rho| above ~%.2f is beyond noise for n=%d.'%(2/np.sqrt(n),n))
    return '\n'.join(L)+'\n'
if __name__=='__main__':
    N=int(sys.argv[1]); Y=int(sys.argv[2]); W=int(sys.argv[3])
    P=draw(N,seed=23); done=set(); R=[]
    if os.path.exists('econ.jsonl'):
        for l in open('econ.jsonl'):
            try: r=json.loads(l); R.append(r); done.add((r['i'],r['dd']))
            except Exception: pass
    todo=[(i,P[i],dd,Y) for i in range(N) for dd in (False,True) if (i,dd) not in done]
    with mp.Pool(W) as pool, open('econ.jsonl','a') as f:
        for r in pool.imap_unordered(job,todo):
            f.write(json.dumps(r)+'\n'); f.flush(); R.append(r)
            if len(R)%10==0: print(len(R),'of',2*N,flush=True)
    txt=analyze(R,Y); open('RESULTS_econ.md','w').write(txt); print(txt)
