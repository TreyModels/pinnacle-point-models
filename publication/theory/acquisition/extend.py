import sys,time,json,math,itertools
from pathlib import Path
import numpy as np,pandas as pd
from run import OUT,DEFAULT
from model import simulate

def design():
    d=json.loads((OUT/'design.json').read_text());refine=[];fb=[];archive=[]
    for c in d['focal']:
        if c['ratio']!=1 or c['bound']<=1.00001:continue
        for r in [.95,1.02,1.05,1.1,1.15,1.25,1.5]:refine.append(c|dict(m=c['bound']*r,ratio=r))
    for c in d['policies']:
        if c['policy']!='speed': continue
        fb.extend([c,c|dict(policy='feedback')])
    for k,m in [(3,1),(4,1),(4,3),(5,3),(5,15),(6,15),(6,100),(3,100)]:archive.append(DEFAULT|dict(k=k,m=m,years=1000))
    out={'refine':refine,'feedback':fb,'archive':archive}
    for phase,rows in out.items():
        for i,c in enumerate(rows):c['cell']=i
    (OUT/'amendment_design.json').write_text(json.dumps(out,indent=2))
    return out

def run(p):
    d=design()[p]; start,n={'refine':(260000,200),'feedback':(270000,50),'archive':(280000,100)}[p]
    file=OUT/(p+'.jsonl');done=set()
    if file.exists():
        for line in file.open():
            x=json.loads(line);done.add((x['cell'],x['seed']))
    with file.open('a',buffering=1) as f:
        st=time.monotonic()
        for c in d:
            for seed in range(start,start+n):
                if (c['cell'],seed) in done:continue
                t=time.monotonic();r=simulate(c,seed);f.write(json.dumps(dict(phase=p,cell=c['cell'],seed=seed,seconds=round(time.monotonic()-t,6),config=c,result=r,version='1.1'))+'\n')
            if c['cell']%10==0: print(p,c['cell'],round(time.monotonic()-st,2),flush=True)
        print(p,len(d)*n,round(time.monotonic()-st,2))

def summarize():
    d=design();from analyze import aggregate,ci_binom
    _,r=aggregate('refine');r=pd.DataFrame(d['refine']).merge(r,on='cell')
    # Use new independent refinement seeds alone for main threshold and archive focal cells only as support.
    for ix,c in r.iterrows():r.loc[ix,['lower','upper']]=ci_binom(c.n,c.n*c.persist)
    r.to_csv(OUT/'refinement_summary.csv',index=False);r2=[]
    for (V,k),g in r.groupby(['V','k']):
        g=g.sort_values('ratio');out=dict(V=V,k=k,bound=g.bound.iloc[0]);
        for threshold in [.5,.9]:
            m=g.m.to_numpy();p=g.persist.to_numpy();hit=np.flatnonzero(p>=threshold)
            i=int(hit[0]) if len(hit) else len(p)
            label='p'+str(int(threshold*100));
            if 0<i<len(p):
                lp=np.log(m[i-1])+(threshold-p[i-1])/(p[i]-p[i-1])*(np.log(m[i])-np.log(m[i-1]));estimate=np.exp(lp)
            else:estimate=np.nan
            out[label]=estimate;out[label+'_low_grid']=m[max(0,i-1)];out[label+'_high_grid']=m[min(i,len(m)-1)]
            out[label+'_status']='bracketed' if 0<i<len(p) else 'left-censored' if i==0 else 'right-censored'
        out['nonmonotone']=bool((np.diff(g.persist)<0).any());r2.append(out)
    pd.DataFrame(r2).to_csv(OUT/'thresholds.csv',index=False);print(pd.DataFrame(r2).to_string(index=False))
    _,f=aggregate('feedback');f=pd.DataFrame(d['feedback']).merge(f,on='cell');f.to_csv(OUT/'feedback_summary.csv',index=False);print(f.groupby('policy')[['late','persist']].mean())
    _,a=aggregate('archive');a=pd.DataFrame(d['archive']).merge(a,on='cell');arch=Path(__file__).resolve().parents[3]/'results'/'e3'/'e3_worlds.jsonl'
    target={(int(c.k),float(c.m)) for _,c in a.iterrows()};g={x:[] for x in target}
    for line in arch.open():
        z=json.loads(line);t=z['t'];key=(t['k'],t['m'])
        if key in target and t['tag']=='main' and t['f']==1 and t['arm']=='teach':g[key].append(z['r'])
    for i,c in a.iterrows():
        vals=g[(c.k,c.m)];a.loc[i,'archive_n']=len(vals);a.loc[i,'archive_persist']=np.mean([x['persist'] for x in vals]);a.loc[i,'archive_late']=np.mean([x['share_late'] for x in vals])
    a['delta_persist']=a.persist-a.archive_persist;a['delta_late']=a.late-a.archive_late;a.to_csv(OUT/'archive_comparison.csv',index=False);print(a[['k','m','archive_n','delta_persist','delta_late']].to_string(index=False))

if __name__=='__main__':
    p=sys.argv[1]
    if p=='summary':summarize()
    else:run(p)
