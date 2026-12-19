"""Summarize new runs with paired per-seed contrasts and independent sampling classifier."""
from collections import defaultdict
import json
from pathlib import Path
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results/robustness'
sys.path.insert(0,str(ROOT/'models/dig'))
import run_p18 as dig_analysis


def read(name):
    return [json.loads(x) for x in (OUT/name).read_text().splitlines() if x.strip()]


def stat(x):
    x=np.asarray(x,float); x=x[np.isfinite(x)]
    if not len(x): return dict(n=0,mean=None,lo=None,hi=None)
    rng=np.random.default_rng(3305); b=x[rng.integers(0,len(x),(4000,len(x)))].mean(1)
    return dict(n=len(x),mean=float(x.mean()),lo=float(np.quantile(b,.025)),hi=float(np.quantile(b,.975)))


def group(rows, family, metrics):
    cells=defaultdict(dict)
    for o in rows:
        t=dict(o['task']); f=t.pop('family',t.pop('tag',None)); seed=t.pop('seed')
        if f!=family or 'result' not in o: continue
        cells[json.dumps(t,sort_keys=True)][seed]=o['result']
    summary=[]
    for k,worlds in sorted(cells.items()):
        d={}
        for name in metrics:
            vals=[]
            for r in worlds.values():
                x=r.get(name)
                if x is None and name=='relight': x=r.get('censor',300)+1
                if isinstance(x,(int,float)): vals.append(x)
            if vals: d[name]=stat(vals)
        summary.append(dict(cell=json.loads(k),metrics=d))
    return summary,cells


def paired(cells,left,right,metric):
    a=cells[json.dumps(left,sort_keys=True)]; b=cells[json.dumps(right,sort_keys=True)]
    def value(r): return r[metric] if r[metric] is not None else r['censor']+1
    return stat([value(a[s])-value(b[s]) for s in sorted(set(a)&set(b))])


def main():
    raw=read('fresh.jsonl'); report={}
    for family,metrics in [('e3',('persist','share_late')),('e3b',('persist','share_late')),('place',('kh_late','kept','net_late')),('river_dry',('kept','mean_kt','sd_kt')),('river_stasis',('kept','mean_kt','sd_kt')),('p21',('relight','food_ret','shared_ret','lit_pre'))]:
        values, cells=group(raw,family,metrics); report[family]=values
        if family=='place':
            contrasts=[]
            for make,decay,ladder in ((.5,.05,False),(.05,.05,False),(.5,.25,False),(.5,.05,True)):
                fixed=dict(trace_sites=1,dwell_years=1,portable_traces=False,p_make=make,decay=decay,ladder=ladder)
                for dwell,portable in ((1,False),(10,False),(1,True)):
                    mobile=dict(fixed,trace_sites=12,dwell_years=dwell,portable_traces=portable)
                    contrasts.append(dict(cell=mobile,difference=paired(cells,mobile,fixed,'kh_late')))
            report['place_paired']=contrasts
        if family=='p21':
            contrasts=[]
            for M,q,life in ((64,.5,1000.),(16384,.5,1000.),(1024,1.,100.)):
                base=dict(M=M,arm='baseline',q_point=q,trace_life=life)
                for arm in ('trace','decoy','place'):
                    other=dict(base,arm=arm)
                    contrasts.append(dict(cell=other,relight=paired(cells,other,base,'relight'),food=paired(cells,other,base,'food_ret')))
            report['p21_paired']=contrasts
    modes=defaultdict(list)
    for o in raw:
        t=o['task']
        if t['family']=='p18': modes[t['mode']].append(o)
    report['p18']={}
    for mode, records in modes.items():
        records.sort(key=lambda x:x['task']['seed']); train=[r for o in records[:2] for r in o['result']]; test=[r for o in records[2:] for r in o['result']]
        d=dig_analysis.discriminate(train,test)
        d['gap_rate']={k:stat([r['n_gap_p']>=2 for r in train+test if r['kind']==k]) for k in ('a','b','c')}
        report['p18'][mode]=d
    for family in ('p22','e1'):
        report[family]=[]
        for o in raw:
            t=o['task']; r=o['result']
            if t['family']!=family: continue
            a=np.asarray(r['inst']); solo=np.asarray(r['solo']); persist=np.asarray(r['persist']); cost=.05
            comparators={'null':np.zeros_like(solo),'solo':solo,'persist':persist}
            if family=='p22':
                best=max(comparators,key=lambda k:comparators[k].mean())
                gains=[stat(a[:,i]-cost-comparators[best]) for i in range(a.shape[1])]
            else:
                comparators['unbundled']=a[:,7]-cost
                best=max(comparators,key=lambda k:comparators[k].mean())
                gains=[stat(a[:,7+i]-.10-comparators[best]) for i in range(7)]
            survival=np.asarray(r['alive'],float)
            surv_gains=[]
            for variant in range(survival.shape[0]):
                ar=survival[variant]
                comps={'null':ar[:,0],'persist':ar[:,1],'solo':ar[:,3]}
                if family=='p22':
                    indexes=[r['surv_names'].index(f'inst_k0.05_f{faith}') for faith in (.8,.9,.95,.99)]
                else:
                    comps['unbundled']=ar[:,4+7]
                    indexes=[4+2*14+7+i for i in range(7)]
                best_surv=max(comps,key=lambda key:comps[key].mean())
                surv_gains.append(dict(best=best_surv,advantage=[stat(ar[:,i]-comps[best_surv]) for i in indexes]))
            report[family].append(dict(cell=t,best=best,gain_over_best_comparator=gains,survival=surv_gains))
    if (OUT/'prophet.jsonl').exists():
        p=read('prophet.jsonl')
        for family in ('standing','returns','shock','shock_followup','medium'):
            report[family],_=group(p,family,('prophet_share','pop','gain','stuck','refounds','empty_band_year_share','pop_in_shock','pop_min','shore_share','forecaster','share'))
    (OUT/'fresh_summary.json').write_text(json.dumps(report,indent=2))

if __name__=='__main__': main()
