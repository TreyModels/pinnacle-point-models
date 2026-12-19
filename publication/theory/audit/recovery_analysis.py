"""Retrospective and prospectively specified right-censored recovery analyses.
All observations have common administrative censor at 300; empirical KM is exact.
Primary uses all worlds, regardless of prebreak success. Pair seeds within cell."""
import json,csv, pathlib, numpy as np
from collections import defaultdict
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=pathlib.Path(__file__).resolve().parent; R=P.parents[2]/'results'
OUT=P/'recovery';OUT.mkdir(exist_ok=True)
tau=300
def read(p):return [json.loads(l) for l in p.open()]
def times(z):
    return np.array([float(r['relight']) if r['relight'] is not None else tau for r in z]),np.array([r['relight'] is not None for r in z])
def km(t,e,censor=tau):
    # Common censor time. Event at tau is counted, censor at tau after event.
    survival=1-np.array([(e & (t<=j)).sum() for j in range(censor+1)])/len(t)
    median=next((j for j,s in enumerate(survival) if s<=.5),None)
    rmst=float(np.mean(np.minimum(t,censor)))
    assert np.isclose(rmst,survival[:-1].sum())
    return survival,median,rmst
def wilson(k,n):
    p=k/n;z=1.96;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return c-h,c+h
def paired(a,b):
    ss=sorted(a.keys()&b.keys())
    if not ss:return {}
    t1,e1=times([a[s] for s in ss]);t2,e2=times([b[s] for s in ss])
    d1=t1-t2;d2=e1.astype(float)-e2.astype(float)
    rng=np.random.default_rng(9214);idx=rng.integers(0,len(ss),(10000,len(ss)))
    lo,hi=np.quantile(d1[idx].mean(1),[.025,.975]);rlo,rhi=np.quantile(d2[idx].mean(1),[.025,.975])
    return dict(n_pairs=len(ss),rmst_diff=d1.mean(),rmst_lo=lo,rmst_hi=hi,recovery_diff=d2.mean(),recovery_lo=rlo,recovery_hi=rhi)
def key(t):return tuple(t.get(k) for k in ['kind','slots','L','M','G_meet','arm','q_name','q_point','mark_noise'])
g=defaultdict(dict)
for p in [R/'p21/p21_worlds.jsonl',R/'p21b/p21b_worlds.jsonl']:
    for r in read(p):
        t=r['task']
        if t['kind'] in ('break','p21b','qpoint1') and 'relight' in r:g[key(t)][t['seed']]=r
new=P/'recovery_new.jsonl';gn=defaultdict(dict)
if new.exists():
    for row in read(new):
        if row['status']=='completed':gn[(row['task']['arm'],row['task']['q_name'])][row['task']['seed']]=row['result']
metrics=[];curves=[];diff=[]
cols=['kind','slots','L','M','G_meet','arm','q_name','q_point','mark_noise']
def add(gr,desc,dataset):
    a=list(gr.values());t,e=times(a);s,med,rmst=km(t,e);lo,hi=wilson(e.sum(),len(e))
    metrics.append(dict(dataset=dataset,**desc,n=len(a),n_recovered=int(e.sum()),p_recovery=float(e.mean()),p_lo=lo,p_hi=hi,km_median=med,rmst300=rmst,legacy_median=float(np.median(np.where(e,t,301))),p_prebreak=float(np.mean([r['lit_pre'] for r in a])),mean_marks_at_return=float(np.mean([r['ntrace_ret'] for r in a]))))
    for j,y in enumerate(s):
        if j==0 or j==tau or y!=s[j-1]:curves.append(dict(dataset=dataset,**desc,t=j,S=y))
for k,z in g.items():
    desc=dict(zip(cols,k));add(z,desc,'archived')
    kind,sl,L,M,G,arm,q,qp,no=k
    base=g.get(('break',sl,L,M,G,'baseline',None,None,None))
    if base and arm!='baseline':diff.append(dict(dataset='archived',contrast='vs baseline',**desc,**paired(z,base)))
for (arm,q),z in sorted(gn.items()):
    desc=dict(kind='confirmation',slots='priced',L=3,M=16384,G_meet=1.,arm=arm,q_name=q,q_point=.5,mark_noise=0.)
    add(z,desc,'new_partial' if len(z)<50 else 'new_complete')
    if arm=='trace' and ('baseline',1) in gn:diff.append(dict(dataset='new',contrast='vs baseline',**desc,**paired(z,gn['baseline',1])))
for q in [.1,.35]:
    if ('trace',.2) in gn and ('trace',q) in gn:
        desc=dict(kind='confirmation',slots='priced',L=3,M=16384,G_meet=1.,arm='trace',q_name=.2,q_point=.5,mark_noise=0.)
        diff.append(dict(dataset='new',contrast=f'q=.2 vs q={q}',**desc,**paired(gn['trace',.2],gn['trace',q])))
for name,z in [('cell_metrics',metrics),('km_curves',curves),('paired_contrasts',diff)]:
    if z:
        with (OUT/(name+'.csv')).open('w') as f:
            w=csv.DictWriter(f,fieldnames=list(z[0]));w.writeheader();w.writerows(z)
fig,axs=plt.subplots(1,2,figsize=(9,3.8),layout='constrained')
for arm,c in zip(['baseline','trace','decoy','place'],['#333333','#0072b2','#d55e00','#009e73']):
    k=('break','priced',3,16384,1.,arm,None,None,None)
    z=g[k];s,_,_=km(*times(list(z.values())));axs[0].step(range(301),s,where='post',label=arm,color=c)
axs[0].set(title='Historical recovery: high difficulty',xlabel='Years since opportunity returned',ylabel='Probability not yet recovered',ylim=(-.02,1.02));axs[0].legend(frameon=False)
qvals=[0,.1,.2,.35,1]
for q,c in zip(qvals,['#666666','#0072b2','#d55e00','#009e73','#cc79a7']):
    k=('p21b','priced',3,16384,1.,'trace',q,.5,0.)
    z=g[k];s,_,_=km(*times(list(z.values())));axs[1].step(range(301),s,where='post',label=f'q={q} archived',color=c)
    if ('trace',q) in gn:
        s,_,_=km(*times(list(gn['trace',q].values())));axs[1].step(range(301),s,where='post',color=c,ls='--',lw=.9)
axs[1].set(title='Naming fraction (dashed: new seeds)',xlabel='Years since opportunity returned',ylim=(-.02,1.02));axs[1].legend(frameon=False,fontsize=8)
for ext in ['pdf','svg','png']:fig.savefig(OUT/f'recovery_km.{ext}',dpi=300)
for m in metrics:
    if m['slots']=='priced' and m['L']==3 and m['M']==16384 and m['G_meet']==1 and ((m['kind']=='break' and m['arm'] in ['baseline','trace','decoy','place']) or (m['kind']=='p21b' and m['q_point']==.5 and m['mark_noise']==0) or m['kind']=='confirmation'):
        print(m['dataset'],m['arm'],m['q_name'],m['n'],m['n_recovered'],round(m['rmst300'],2),m['km_median'],round(m['p_prebreak'],2),round(m['mean_marks_at_return'],1))
for d in diff:
    if d['dataset']=='new':print(d)
