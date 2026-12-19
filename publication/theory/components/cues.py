"""Explicit candidate-level inference from subsets of production settings."""
from __future__ import annotations
import itertools, math, json, pathlib, time
import numpy as np

OUT=pathlib.Path(__file__).resolve().parent.parent/'results'/'components'

def subset(true,V,size,q,rng):
    if size==V:return np.arange(V,dtype=int)
    others=np.array([x for x in range(V) if x!=true]); yes=rng.random()<q
    if yes:return np.sort(np.r_[true,rng.choice(others,size-1,replace=False)])
    return np.sort(rng.choice(others,size,replace=False))


def likelihood(V,size,q,allowed):
    # All subsets of given size are equally likely conditional on inclusion or exclusion.
    if size==V:return np.ones(V)
    isin=np.full(V,False);isin[allowed]=True
    return np.where(isin,q/math.comb(V-1,size-1),(1-q)/math.comb(V-1,size))


def candidates(k,V):return np.array(list(itertools.product(range(V),repeat=k)))


def infer(k,V,channels,seed,space=None):
    rng=np.random.default_rng(seed);space=candidates(k,V) if space is None else space
    true=rng.integers(0,V,size=k);N=len(space);true_idx=int(np.ravel_multi_index(tuple(true),[V]*k))
    l=np.ones((k,V)); hard=np.ones((k,V),bool); cues=[]
    for d,size,q in channels:
        allowed=subset(true[d],V,size,q,rng);l[d]*=likelihood(V,size,q,allowed)
        mask=np.zeros(V,bool);mask[allowed]=True;hard[d]&=mask;cues.append((int(d),allowed.tolist()))
    unnorm=np.ones(N);support=np.ones(N,bool)
    for i in range(k):
        unnorm*=l[i,space[:,i]];support&=hard[i,space[:,i]]
    if unnorm.sum()==0:raise AssertionError('impossible observation under generating model')
    posterior=unnorm/unnorm.sum()
    entropy=float(-np.sum(posterior[posterior>0]*np.log2(posterior[posterior>0])))
    tie=rng.random(N)
    order=np.lexsort((tie,-posterior)); bayes=int(np.flatnonzero(order==true_idx)[0])+1
    expected=float(np.dot(posterior[order],np.arange(1,N+1)))
    shuff=np.argsort(tie);unif=int(np.flatnonzero(shuff==true_idx)[0])+1
    K=int(support.sum()); h=int(np.sum(support & (tie<tie[true_idx])))+1 if support[true_idx] else None
    # Random-priority exponential race samples weighted configurations without replacement.
    w=np.full(N,.3/N)
    if K:w[support]+=.7/K
    else:w[:]=1/N
    priority=-np.log(np.maximum(tie,np.finfo(float).tiny))/w
    mix=int(np.sum(priority<priority[true_idx]))+1
    return dict(k=k,V=V,seed=seed,channels=channels,true=true.tolist(),cues=cues,support=K,entropy=entropy,expected_rank=expected,ranks={'hard':h,'mixed':mix,'bayes':bayes,'uniform':unif})


def configs():
    for q in (.2,.4,.6,.8,1.): yield 'named_q'+str(q),4,5,[(0,1,q),(1,1,q)]
    yield 'none',4,5,[]
    for q in (0.5,.8,1.):
        yield 'exact2_q'+str(q),4,4,[(0,1,q),(1,1,q)]
        yield 'subset4_q'+str(q),4,4,[(i,2,q) for i in range(4)]
    yield 'conflict',4,5,[(0,1,.8),(0,1,.2),(1,1,.8),(1,1,.2)]
    yield 'conflict_equal',4,5,[(0,1,.8),(0,1,.8),(1,1,.8),(1,1,.8)]
    yield 'eliminate',4,5,[(i,4,.9) for i in range(4)]
    yield 'place_only',4,5,[(i,5,1.) for i in range(4)]
    yield 'small_k3',3,3,[(0,1,.8),(1,2,.8)]
    yield 'large_k5',5,5,[(0,1,.8),(1,2,.8)]


def main():
    OUT.mkdir(parents=True,exist_ok=True);fn=OUT/'cue_worlds.jsonl'
    cfg=list(configs());done={(x['config'],x['seed']) for line in fn.read_text().splitlines() if (x:=json.loads(line))} if fn.exists() else set()
    with fn.open('a') as f:
        for name,k,V,ch in cfg:
            space=candidates(k,V)
            start=time.monotonic()
            for seed in range(51001,51501):
                if (name,seed) in done:continue
                row=infer(k,V,ch,seed,space);f.write(json.dumps(dict(config=name,status='complete',**row),separators=(',',':'))+'\n')
            f.flush();print(name,round(time.monotonic()-start,2),flush=True)

if __name__=='__main__':main()
