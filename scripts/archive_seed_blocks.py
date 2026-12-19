"""Independent summaries of archived seed blocks. Writes counts, means, and split range per design cell."""
from collections import defaultdict
import csv
import gzip
import json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/robustness'


def load(rel):
    p=ROOT/rel
    if p.suffix=='.json': return json.loads(p.read_text())
    op=gzip.open if p.suffix=='.gz' else open
    with op(p,'rt') as f: return [json.loads(l) for l in f if l.strip()]


def flat(rows, group, metrics, seed='seed'):
    for row in rows:
        if 'error' in row: continue
        yield {k:row.get(k) for k in group},row[seed],{k:row.get(k) for k in metrics}


def nested(rows, task, result, metrics):
    for row in rows:
        if 'error' in row: continue
        t=dict(row[task]); seed=t.pop('seed'); r=row[result] if result else row
        values={k:r.get(k) for k in metrics}
        if 'relight' in metrics and 'censor' in r:
            values['relight_censored']=r['relight'] if r['relight'] is not None else r['censor']+1
        yield t,seed,values


def arrays(rows, fields):
    for row in rows:
        cell={k:row[k] for k in ('R','S','tau','la') if k in row}
        for key in fields:
            arr=np.array(row[key]); arr=arr if arr.ndim==2 else arr[:,None]
            for i,x in enumerate(arr):
                yield cell,i,{f'{key}_{j}':v for j,v in enumerate(x)}


def source_records():
    for name,arm in (('tree','w'),('alloc','al'),('p5','arm'),('p6','arm')):
        rel=f'results/{name}_mc.json'
        yield name,(({arm:r[arm]},r['i'],{k:r['o'].get(k) for k in ('lev_coast','lev_inland','pop_coast','skills_pp_coast','perform_coast')}) for r in load(rel))
    for p in (7,8,9,11,12,13,14,15):
        yield f'p{p}',(({'cell':key[:-1]},key[-1],r) for key,r in load(f'results/p{p}_mc.json'))
    yield 'p10',(({'s':key['s']},seed,r) for seed,key,r in load('results/p10_mc.json'))
    for name in ('p16_stage1','p16_checks'):
        yield name,flat(load(f'results/{name}.json')['worlds'],('tag','rung','d','s','Y','set'),('forecaster','share','gain','holders','pop'))
    for name in ('e3','e3b','e3c','place_capture'):
        path=f'results/{name}/{name}_worlds.jsonl' if name!='place_capture' else 'results/place_capture/raw.jsonl'
        yield name,nested(load(path),'t','r',('persist','share_late','p','s','kh_late','kept','net_late'))
    for name in ('p21','p21b'):
        yield name,nested(load(f'results/{name}/{name}_worlds.jsonl'),'task',None,('relight','food_ret','shared_ret','prac_share_ss','lit_pre'))
    for name in ('p19_main','p19_thresh','p19_robust','p19_explore'):
        yield name,flat(load(f'results/{name}.jsonl'),('tag','arm','xarm','world','sigma','secret','must','B','contact_mult','n_d','nd_mult'),('held90','bandfc','wrong_lock','false_by','cult_alive'))
    for stage in ('A','B','C'):
        yield 'e2'+stage,flat(load(f'results/e2/stage{stage}.jsonl'),('stage','arm','regime','T','d','q','s_buf'),('enc_rv','enc','held90','bandfc','surv40','wrong_lock'))
    for name in ('e1','p22'):
        yield name,arrays(load(f'results/{name}/{name}_cells.jsonl'),('solo','persist','oracle','inst'))
    yield 'festival2',flat(load('results/festival2/raw.jsonl.gz'),('cell',),('food','l3_end','l2_end','att','guest_att','host_att'))
    for path in sorted((ROOT/'results/p17/raw').glob('*.json')):
        rows=json.loads(path.read_text()).get('rows',[])
        if not rows: continue
        yield 'p17/'+path.stem,flat(rows,('tag','K','cult','batch','L','arm'),('T','burn_T','burn_end','st_true','st_tide_false'),seed='world')
    def review_rows():
        for x in load('results/review/reruns.jsonl'):
            if 'out' not in x: continue
            key=x['key']; tag=x['tag']
            cell=key[:2]+key[3:] if tag=='p16' else key[:-1]
            seed=key[2] if tag=='p16' else key[-1]
            yield dict(tag=tag,mode=x['mode'],cell=cell),seed,x['out']
    yield 'review',review_rows()
    for p in sorted((ROOT/'results/p20').glob('*.jsonl')):
        yield 'p20/'+p.stem,nested(load(p.relative_to(ROOT)),'task',None,('stable','stable_share','lost_total','sign_gain','count_gain'))
    for dir in ('earlier/domus-tide','earlier/domus-toy'):
        for p in (ROOT/dir).glob('*mc*.json*'):
            rows=load(p.relative_to(ROOT))
            if not rows or not isinstance(rows[0],dict) or 'o' not in rows[0]: continue
            yield p.stem+' (earlier)',(({k:v for k,v in r.items() if k not in ('i','p','o','seed')},r.get('i',r.get('seed',i)),r['o']) for i,r in enumerate(rows))


def main():
    fields=['experiment','cell','metric','n','mean','early_mean','late_mean','odd_mean','even_mean','min_block','max_block','duplicate_metric_rows']
    with (OUT/'archive_seed_blocks.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n'); w.writeheader()
        for exp,data in source_records():
            cells=defaultdict(dict); dup=defaultdict(int)
            for cell,seed,out in data:
                cell=json.dumps(cell,sort_keys=True)
                for metric,v in out.items():
                    if isinstance(v,(float,int,np.number)) and np.isfinite(v):
                        k=(cell,metric)
                        if seed in cells[k]: dup[k]+=1
                        cells[k][seed]=float(v)
            for (cell,metric),vs in cells.items():
                vals=np.array([vs[k] for k in sorted(vs)]); n=len(vals)
                if not n: continue
                blocks=[vals[:n//2],vals[n//2:],vals[::2],vals[1::2]]
                means=[x.mean() if len(x) else np.nan for x in blocks]
                w.writerow(dict(experiment=exp,cell=cell,metric=metric,n=n,mean=vals.mean(),early_mean=means[0],late_mean=means[1],odd_mean=means[2],even_mean=means[3],min_block=np.nanmin(means),max_block=np.nanmax(means),duplicate_metric_rows=dup[cell,metric]))
            print(exp,len(cells),'metric cells',flush=True)

if __name__=='__main__': main()
