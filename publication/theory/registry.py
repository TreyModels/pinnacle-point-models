"""Machine-readable cross-family file and configuration registry. Run from any location."""
import json,csv,hashlib,collections,datetime,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
files=sorted([*P.glob('results/acquisition/*.jsonl'),*P.glob('results/components/*.jsonl'),*P.glob('results/residence/*.jsonl'),P/'audit/recovery_new.jsonl'])
rows=[];configs=[]
for f in files:
 rel=str(f.relative_to(P));family=rel.split('/')[1] if rel.startswith('results/') else 'recovery';stem=f.stem
 sha=hashlib.sha256();seeds=[];count=0;missing=0;runtime=0.;g=collections.defaultdict(list);err=0
 with f.open('rb') as stream:
  for ln in stream:
   sha.update(ln);d=json.loads(ln);count+=1
   if d.get('status')=='failed' or 'error' in d:err+=1
   c=d.get('config',d.get('params',d.get('task',{})));c=c if isinstance(c,dict) else {'named_config':c};seed=d.get('seed',c.get('seed',d.get('trial')))
   if seed is not None:seeds.append(seed)
   else:missing+=1
   secs=d.get('seconds',d.get('elapsed_seconds',0.)) or 0.;runtime+=float(secs)
   cid=str(d.get('cell',d.get('cell_id',d.get('condition',c.get('q_name',c.get('named_config','unknown'))))))
   g[cid].append((seed,secs,{k:v for k,v in c.items() if k!='seed'}))
 if family=='acquisition':spec='acquisition/spec.md; acquisition/amendment.md';version='3eb98ec / amendment source; acquisition/registry.json';cl='prospective';cl='retrospective archival replication' if stem=='archive' else 'post-primary prescribed refinement' if stem in ['refine','feedback'] else cl
 elif family=='components':spec='components/spec.md; components/extension_spec.md';version='69ad9f6 / a7b9ce7 and extension f7406ea; components/report.md';cl='post-primary confirmation or extension' if 'extension' in stem or 'archive' in stem else 'prospective'
 elif family=='recovery':spec='audit/recovery_spec.md';version='aec93a3; original a78cb7f code';cl='post-primary prospective confirmation'
 else:
  spec='specs/residence.md';version='2d4efa5';cl='prospective'
  if stem.startswith(('social','hysteresis')):spec='specs/connectivity.md';version='0de4f4e';cl='post-primary connectivity or initial-state extension'
  if stem=='source_cap':spec='specs/cap-source-check.md';version='4a85508';cl='post-primary source check'
  if stem=='target-check':spec='specs/target-selection-check.md';version='db4a1a1';cl='post-primary target allocation diagnostic'
  if stem=='confirmation':spec='specs/residence-confirmation.md';version='6b95cac / rank_renewal_v2';cl='frozen-prediction independent-seed confirmation'
  if stem.startswith('ceiling_metrics'):cl='exact replay to extract additional 100-year sustained metric';version='rank_renewal_v2';spec='specs/residence.md and replay_growth_metrics.py'
 row=dict(file=rel,family=family,classification=cl,model_revision=version,spec=spec,records=count,configuration_groups=len(g),seed_min=min(seeds) if seeds and all(isinstance(x,(float,int)) for x in seeds) else '',seed_max=max(seeds) if seeds and all(isinstance(x,(float,int)) for x in seeds) else '',rows_without_seed_field=missing,reported_seconds=round(runtime,3),error_rows=err,sha256=sha.hexdigest());rows.append(row)
 for cid,v in g.items():
  s=[x[0] for x in v if isinstance(x[0],(int,float))];configs.append(dict(file=rel,cell=cid,records=len(v),seed_min=min(s) if s else '',seed_max=max(s) if s else '',seconds=round(sum(x[1] for x in v),3),example_params=json.dumps(v[0][2],sort_keys=True),classification=cl,model_revision=version,status='recorded'))
for name,data in [('execution_manifest.csv',rows),('configuration_registry.csv',configs)]:
 with (P/name).open('w') as f:w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
print('files',len(rows),'records',sum(r['records'] for r in rows),'configuration/file groups',len(configs));print('errors',sum(r['error_rows'] for r in rows))
