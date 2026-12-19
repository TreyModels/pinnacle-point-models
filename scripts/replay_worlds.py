"""Replay one or two deterministically selected archived worlds at original parameters."""
import gzip, json, math, os, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for d in ('prophet','cult_network','clock','festival','opaque','niche'):
    sys.path.insert(0,str(ROOT/'models'/d))


def same(a,b):
    if isinstance(a,dict) and isinstance(b,dict): return set(a)==set(b) and all(same(a[k],b[k]) for k in a)
    if isinstance(a,(list,tuple)) and isinstance(b,(list,tuple)): return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
    if isinstance(a,(float,int)) and isinstance(b,(float,int)): return (math.isnan(a) and math.isnan(b)) or math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-12)
    return a==b


def rows(path):
    with (gzip.open(path,'rt') if str(path).endswith('.gz') else open(path)) as f:
        return [json.loads(l) for l in f]


def compare(f,name,old,new):
    mismatches=[k for k in old if k not in new or not same(old[k],new[k])]
    row=dict(name=name,fields=len(old),mismatches=mismatches,old={k:old[k] for k in mismatches},new={k:new.get(k) for k in mismatches})
    f.write(json.dumps(row)+'\n'); f.flush(); print(name,'matched' if not mismatches else mismatches,flush=True)


def main():
    with (ROOT/'results/robustness/world_replays.jsonl').open('w') as f:
        from mc_place_capture import one
        old=rows(ROOT/'results/place_capture/raw.jsonl')[0]; compare(f,'place',old['r'],one(old['t'])['r'])
        from mc_p21 import one
        old=rows(ROOT/'results/p21/p21_worlds.jsonl')[0]; new=one(old['task']); compare(f,'P21',{k:v for k,v in old.items() if k not in ('secs','task')},new)
        import run_p19
        old=rows(ROOT/'results/p19_main.jsonl')[0]; spec={k:old[k] for k in ('tag','arm','sigma','secret','must','seed','n_d')}; compare(f,'P19',old,run_p19.job(spec))
        import run_e2
        for stage in ('A','B'):
            old=rows(ROOT/f'results/e2/stage{stage}.jsonl')[0]; spec={k:old[k] for k in ('stage','regime','T','d','q','seed','_k')}; spec.update({k:old[k] for k in ('arm','s_buf') if k in old}); compare(f,'E2 '+stage,old,run_e2.job(spec))
        import run_festival2
        old=rows(ROOT/'results/festival2/raw.jsonl.gz')[0]; conf=next(kw for cell,kw,_ in run_festival2.cells() if cell==old['cell']); compare(f,'Festival2',old,run_festival2.work((old['cell'],conf,old['seed'])))
        os.chdir(ROOT/'models/prophet')
        import review_reruns as rr
        ref=rows(ROOT/'results/review/reruns.jsonl')
        for tag,mode,job_list in [('p9','earned',rr.p9('earned')),('p14','earnedcal',rr.p14('earnedcal'))]:
            old=next(o for o in ref if o['tag']==tag and o['mode']==mode)
            job=next(j for j in job_list if list(j[2])==old['key']); new=rr.one(job)
            compare(f,tag+' '+mode,old['out'],new['out'])

if __name__=='__main__': main()
