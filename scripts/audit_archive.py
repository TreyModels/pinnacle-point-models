"""Inventory tracked numeric outputs and replay existing analysis routines."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/robustness'


def scan():
    paths = subprocess.check_output(['git', 'ls-files', 'results', 'earlier'], cwd=ROOT, text=True).splitlines()
    records = []
    for rel in paths:
        path = ROOT/rel
        if not (path.suffix in ('.json', '.jsonl', '.csv') or path.name.endswith('.jsonl.gz')): continue
        row = dict(file=rel, size=path.stat().st_size, sha256=hashlib.sha256(path.read_bytes()).hexdigest(), records=0, reported_errors=0, parse_error='')
        try:
            if path.suffix == '.json':
                obj = json.loads(path.read_text()); row['records'] = len(obj) if isinstance(obj, (list,dict)) else 1
                if isinstance(obj,list): row['reported_errors'] = sum(isinstance(x,dict) and 'error' in x for x in obj)
            elif path.suffix == '.csv':
                with path.open(newline='') as f: row['records'] = max(sum(1 for _ in csv.reader(f))-1,0)
            else:
                op = gzip.open if path.suffix == '.gz' else open
                with op(path,'rt') as f:
                    for line in f:
                        if not line.strip(): continue
                        obj=json.loads(line); row['records']+=1; row['reported_errors']+=int(isinstance(obj,dict) and 'error' in obj)
        except Exception as exc: row['parse_error']=repr(exc)
        records.append(row)
    with (OUT/'archive_manifest.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n'); writer.writeheader(); writer.writerows(records)
    for row in records:
        if row['parse_error'] or row['reported_errors']: print('FLAG',row['file'],row['reported_errors'],row['parse_error'])
    print('Tracked numeric output files:',len(records), 'parse failures:',sum(bool(r['parse_error']) for r in records))


def replay():
    d=OUT/'reanalysis'; d.mkdir(exist_ok=True)
    for name in ('e3','e3b','e3c','p21','p21b','p22','e2'): (d/name).mkdir(exist_ok=True)
    # Existing drivers. Output to a new directory wherever supported.
    for p in ('stageA.jsonl','stageB.jsonl','stageC.jsonl'):
        dest=d/'e2'/p
        if not dest.exists(): dest.symlink_to(ROOT/'results/e2'/p)
    fest=d/'festival2_raw.jsonl'
    if not fest.exists():
        import shutil
        with gzip.open(ROOT/'results/festival2/raw.jsonl.gz','rb') as src, fest.open('wb') as dst: shutil.copyfileobj(src,dst)
    jobs=[
      ('e3',['models/opaque/analyze_e3.py','results/e3/e3_worlds.jsonl',str(d/'e3')], [('e3/tables.md','e3/tables.md'),('e3/summary.json','e3/summary.json')]),
      ('e3b',['models/parts/analyze_e3b.py','results/e3b/e3b_worlds.jsonl',str(d/'e3b')],[('e3b/tables.md','e3b/tables.md'),('e3b/summary.json','e3b/summary.json')]),
      ('e3c',['models/opaque/analyze_e3c.py','results/e3c/e3c_worlds.jsonl',str(d/'e3c')],[('e3c/tables.md','e3c/tables.md'),('e3c/summary.json','e3c/summary.json')]),
      ('place',['models/opaque/analyze_place_capture.py','results/place_capture/raw.jsonl',str(d/'place.md')],[('place_capture/tables.md','place.md')]),
      ('p21',['models/niche/analyze_p21.py','results/p21/p21_worlds.jsonl',str(d/'p21')],[('p21/tables.md','p21/tables.md'),('p21/summary.json','p21/summary.json')]),
      ('p21b',['models/niche/analyze_p21b.py','results/p21b/p21b_worlds.jsonl','results/p21/p21_worlds.jsonl',str(d/'p21b')],[('p21b/tables.md','p21b/tables.md'),('p21b/summary.json','p21b/summary.json')]),
      ('e1',['models/carrier/analyze_e1.py','results/e1/e1_cells.jsonl'],[('e1/tables.md','e1.stdout.txt')]),
      ('e2',['models/clock/analyze_e2.py',str(d/'e2')],[('e2/tables.md','e2/tables.md'),('e2/summary.json','e2/summary.json')]),
      ('e2_baseline',['models/clock/analyze_e2_baseline.py','results/e2_baseline/runs.jsonl','results/p19_thresh.jsonl'],[('e2_baseline/summary.txt','e2_baseline.stdout.txt')]),
      ('p22',['models/returncycle/analyze_p22.py','results/p22/p22_cells.jsonl',str(d/'p22')],[('p22/tables.md','p22/tables.md'),('p22/summary.json','p22/summary.json')]),
      ('festival2',['models/festival/analyze_festival2.py',str(fest),str(d/'festival2.md')],[('festival2/tables.md','festival2.md')]),
      ('p18',['models/dig/tables_p18.py'],[]),
      ('p19',['models/cult_network/analyze_p19.py'],[('p19_tables.md','p19.stdout.txt')]),
      ('p20',['models/numeracy/analyze_p20.py',*[str(p) for p in sorted((ROOT/'results/p20').glob('*.jsonl'))]],[('p20/tables.md','p20.stdout.txt')]),
      # P17 analyser writes summary into the isolated worktree; capture comparison before/after.
      ('p17',['models/p17/analyse_p17.py'],[('p17/tables.md','p17.stdout.txt')]),
    ]
    with (OUT/'reanalysis_log.jsonl').open('w') as f:
        for name,args,checks in jobs:
            start=time.monotonic()
            result=subprocess.run([sys.executable,*args],cwd=ROOT,capture_output=True,text=True)
            (d/(name+'.stdout.txt')).write_text(result.stdout); (d/(name+'.stderr.txt')).write_text(result.stderr)
            comparisons=[]
            for src,dst in checks:
                a,b=ROOT/'results'/src,d/dst
                comparisons.append(dict(original=src, replay=dst, exists=a.exists() and b.exists(), identical=a.exists() and b.exists() and a.read_bytes()==b.read_bytes()))
            row=dict(name=name,returncode=result.returncode,seconds=time.monotonic()-start,comparisons=comparisons)
            f.write(json.dumps(row)+'\n'); f.flush(); print(name,result.returncode,f'{row["seconds"]:.1f}s',comparisons,flush=True)
    fest.unlink()
    for p in ('stageA.jsonl','stageB.jsonl','stageC.jsonl'): (d/'e2'/p).unlink()


if __name__=='__main__':
    if 'replay' in sys.argv: replay()
    else: scan()
