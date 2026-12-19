"""Independent-seed, targeted stress experiments. Write one record per job, resumable."""
import itertools
import json
import multiprocessing as mp
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for directory in ('opaque','parts','niche','river_coast','returncycle','carrier','dig'):
    sys.path.insert(0, str(ROOT/'models'/directory))
import e3, e3c, e3b, p21, rc, p22, e1, dig


def tasks():
    jobs = []
    def add(family, **params):
        jobs.append(dict(family=family, **params))
    for seed in range(201, 209):
        for k,m in itertools.product((3,6), (1.,3.,10.)):
            add('e3', seed=seed, k=k, m=m, arm='teach')
        for n,b,m in itertools.product((0,3),(0.,2.),(2.,3.)):
            add('e3b', seed=seed, n=n, b=b, m=m)
        for site,dwell,portable in ((1,1,False),(12,1,False),(12,10,False),(12,1,True)):
            for make,decay,ladder in ((.5,.05,False),(.05,.05,False),(.5,.25,False),(.5,.05,True)):
                add('place', seed=seed, trace_sites=site, dwell_years=dwell, portable_traces=portable, p_make=make, decay=decay, ladder=ladder)
        for regime,corr in itertools.product(('river','coast'),(.1,.9)):
            add('river_dry', seed=seed, regime=regime, flood_corr=corr)
        for inv,ladder in itertools.product((0.,.02),(False,True)):
            add('river_stasis', seed=seed, inv=inv, ladder=ladder)
        for M, arm in itertools.product((64,16384),('baseline','trace','decoy','place')):
            add('p21', seed=seed, M=M, arm=arm, q_point=.5, trace_life=1000.)
        for arm in ('baseline','trace','decoy','place'):
            add('p21', seed=seed, M=1024, arm=arm, q_point=1., trace_life=100.)
    for R,S,tau,la in itertools.product((7.,35.,100.),(1.,3.),(.5,8.),(5,15)):
        add('p22', R=R, S=S, tau=tau, learn_age=la, seed=12022)
    for R,S in itertools.product((7.,35.,100.),(1.,3.)):
        add('e1', R=R, S=S, seed=12022)
    for mode in ('prior','mid','no_drowning','dense'):
        for seed in range(310,314):
            add('p18', seed=seed, mode=mode)
    # Interleave families, so a shorter run still covers multiple mechanisms.
    groups = [[t for t in jobs if t['family']==f] for f in ('p18','p22','e1','e3','e3b','place','river_dry','river_stasis','p21')]
    return [t for row in itertools.zip_longest(*groups) for t in row if t is not None]


def one(task):
    t = dict(task); f = t.pop('family'); start = time.monotonic()
    try:
        if f=='e3':
            r=e3.run(**t)
        elif f=='e3b':
            net=e3b.make_network(5,t.pop('n'),t.pop('b'))
            r=e3b.run(**t,arm='teach',net=net,early_stop=True)
        elif f=='place':
            r=e3c.run(**t,ratchet=True,years=1200,m=2.,s=.5)
        elif f=='river_dry':
            r=rc.run(**t,years=1200,crash_year=None,rule='prestige',m=3.3,inv=.25,flood_sd=.45,dry_start=400,dry_len=300,dry_loss=.8,dry_food=.5,dry_var=2.)
        elif f=='river_stasis':
            r=rc.run(**t,years=1500,crash_year=None,rule='prestige',m=3.3,start_level=4)
        elif f=='p21':
            r=p21.summarize(p21.run(**t,L=3,slots='priced',G_meet=1.))
        elif f=='p22':
            r=p22.run_cell(**t,reps=160,fs=(.8,.9,.95,.99))
        elif f=='e1':
            r=e1.run_cell(**t,reps=160,cell_id=1)
        elif f=='p18':
            rng=np.random.default_rng(t['seed']); mode=t['mode']
            fixed={'drowned_frac':0.,'wash_prob':0.,'low_sea_occ':1.} if mode=='no_drowning' else {'layers_med':40,'n_sites':30,'vol_med':2.} if mode=='dense' else {}
            r=[]
            for kind in itertools.islice(itertools.cycle(('a','c','b','c')),120):
                p=dig.mid_params() if mode=='mid' else dig.draw_params(rng)
                p.update(fixed)
                r.append(dig.run_one(kind,p,rng))
        return dict(task=task,result=r,seconds=round(time.monotonic()-start,2))
    except Exception as exc:
        return dict(task=task,error=repr(exc))


def serial(value):
    if isinstance(value,np.ndarray): return value.tolist()
    if isinstance(value,np.generic): return value.item()
    raise TypeError(type(value))


def main():
    out=ROOT/'results/robustness/fresh.jsonl'
    done={json.dumps(o['task'],sort_keys=True) for line in out.read_text().splitlines() if 'result' in (o:=json.loads(line))} if out.exists() else set()
    pending=[t for t in tasks() if json.dumps(t,sort_keys=True) not in done]
    print(len(pending),'pending',flush=True)
    with out.open('a') as fh, mp.Pool(int(sys.argv[1])) as pool:
        for i,row in enumerate(pool.imap_unordered(one,pending,chunksize=1),1):
            fh.write(json.dumps(row,default=serial)+'\n'); fh.flush()
            if 'error' in row or i%20==0: print(i,row['task']['family'],row.get('error',''),flush=True)

if __name__=='__main__':
    main()
