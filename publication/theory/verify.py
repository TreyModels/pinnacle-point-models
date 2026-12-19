import csv,hashlib,json,subprocess,sys, pathlib
P=pathlib.Path(__file__).resolve().parent
for dir,args in [('acquisition',['tests.py']),('components',['-m','unittest','-v','test_model.py','test_cues.py']),('residence',['-m','unittest','-v','test_model.py'])]:
 subprocess.run([sys.executable,*args],cwd=P/dir,check=True)
with (P/'execution_manifest.csv').open() as fh:
 manifest=list(csv.DictReader(fh))
for r in manifest:
 f=P/r['file']; assert f.exists(),f;h=hashlib.sha256();n=0
 with f.open('rb') as fh:
  for l in fh:h.update(l);json.loads(l);n+=1
 assert n==int(r['records']) and h.hexdigest()==r['sha256'],r['file']
assert len(manifest)==37
for x in json.loads((P/'audit/replays.json').read_text()):assert x['status']=='identical',x['driver']
print('Verified records',sum(int(r['records']) for r in manifest),'files',len(manifest),'archive driver checks 6')
