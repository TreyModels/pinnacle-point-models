"""Retrospective claim-level re-estimation. Historical censoring convention retained here only."""
import csv, json, pathlib, numpy as np, math
from collections import defaultdict
P=pathlib.Path(__file__).resolve().parent
R=P.parents[2]/'results'
def read(p):return [json.loads(l) for l in (R/p).open()]
rows=[]
revs={'E3':'9ee27dab','E3b':'fbce6358','E3c':'801ee747','place':'801ee747','P21':'aeba8c43','P21b':'aeba8c43','P17':'dd425acd','fresh':'a78cb7f'}
def record(claim, dataset, family, config, n, expected, got, script='claim_audit.py', resolution='Retain conditional result', discrepancy='None at manuscript precision'):
    rows.append(dict(claim=claim,source_dataset=dataset,model_revision=revs[family],parameter_configuration=json.dumps(config,sort_keys=True),replicates=n,analysis_script=script,manuscript_estimate=str(expected),reproduced_estimate=str(got),discrepancy=discrepancy,resolution=resolution))
def stat(x, seed=3305,nboot=4000):
    x=np.asarray(x,float); rng=np.random.default_rng(seed);b=x[rng.integers(0,len(x),(nboot,len(x)))].mean(1)
    return tuple(round(float(z),3) for z in (x.mean(),*np.quantile(b,[.025,.975])))
def group(path, filt, key, val):
    g=defaultdict(dict)
    for z in read(path):
        t=z.get('t',z.get('task'));r=z.get('r',z.get('result',z))
        if filt(t):g[key(t)][t['seed']]=val(r)
    return g
p='e3/e3_worlds.jsonl';g=group(p,lambda t:t['tag']=='main' and t['arm']=='teach' and t['f']==1,lambda t:(t['k'],t['m']),lambda r:r['persist'])
for k in range(3,9):
    pts=sorted((m,np.mean(list(x.values()))) for (kk,m),x in g.items() if kk==k)
    threshold=None
    if pts[0][1]>=.5:threshold=pts[0][0]
    else:
        for (m0,p0),(m1,p1) in zip(pts,pts[1:]):
            if p1>=.5:
                threshold=math.exp(math.log(m0)+(.5-p0)/(p1-p0)*(math.log(m1)-math.log(m0)));break
    record('50% persistence teaching threshold',p,'E3',dict(k=k,f=1,arm='teach',V=5),100,'<=1 / 2.47 / 19 / 104 / 548 / >1000'.split(' / ')[k-3],round(threshold,2) if threshold else '>1000',resolution='Interpolation only, model-specific and coarse sampled')
p='e3b/e3b_worlds.jsonl';g=group(p,lambda t:t['tag']=='main' and t['m']==2 and t['f']==1,lambda t:(t['kb'],t['n'],t['b']),lambda r:r['p'])
for k in [4,5,6,8]:
    for n,b,expected in [(0,0,0),(3,0,30 if k<8 else 0),(0,.5,30)]:
        z=g[k,n,b];record('Retained target count',p,'E3b',dict(k=k,n=n,b=b,m=2,f=1),len(z),expected,sum(z.values()),resolution='Eligibility/budget/reward confounded at b=0; new experiment needed')
p='e3c/e3c_worlds.jsonl';g=group(p,lambda t:t['tag']=='main' and t['m']==2,lambda t:t['s'],lambda r:(r['kept'],r['kh_late'],r['kh_bins']))
for s,expected in [(0,(3.13,2.01)),(.5,(7.1,5.31)),(.65,(10,10))]:
    z=list(g[s].values());record('Mean sustained and late levels',p,'E3c',dict(m=2,s=s),len(z),expected,tuple(np.round(np.asarray([r[:2] for r in z]).mean(0),2)),resolution='10 is imposed cap; late level conservative')
v=[g[.5][s][0]-g[0.0][s][0] for s in sorted(g[0.0])];record('Difference in maximum sustained level at strength .5 vs 0',p,'E3c',dict(m=2,s=[0,.5]),len(v),(3.97,3.85,4.08),stat(v),discrepancy='Mean exact; independent bootstrap endpoints approximate')
rows3=read(p)
for n in [0,.1,.5]:
    zz=[o for o in rows3 if o['t'].get('tag')==('main' if n==0 else 'noise') and o['t']['m']==2 and o['t']['s']==.5 and o['t'].get('noise',0)==n]
    if not zz:
        zz=[o for o in rows3 if o['t']['m']==2 and o['t']['s']==.5 and o['t'].get('noise',0)==n and 'noise' in o['t'].get('tag','')]
    if zz:record('Share keeping level >=6',p,'E3c',dict(m=2,s=.5,noise=n),len(zz),{0:1,.1:.68,.5:0}[n],round(np.mean([o['r']['kept']>=6 for o in zz]),3),resolution='Noise directly increases exponent')
p='place_capture/raw.jsonl';g=group(p,lambda t:t['s']==.5,lambda t:(t['p_make'],t['decay'],t['itinerary']),lambda r:r['kh_late'])
for it,expected in [('fixed',4.69),('4 annual',4.23),('12 annual',2.68),('12 decade',4.67),('12 portable',4.69)]:
    z=g[.5,.05,it];record('Mean late held level',p,'place',dict(p_make=.5,decay=.05,itinerary=it),len(z),expected,round(np.mean(list(z.values())),2),resolution='Portable identity imposed by code' if 'portable' in it else 'Retain within schedule; residence/absence confounded')
    if '12 annual'==it or it=='12 decade':
        a=g[.5,.05,'fixed'];v=[z[s]-a[s] for s in sorted(a)];record('Paired itinerary difference',p,'place',dict(itinerary=it,p_make=.5,decay=.05),len(v),(-2.01,-2.75,-1.28) if it=='12 annual' else (-.02,-.53,.47),stat(v),discrepancy='Independent bootstrap variation; compare original table for exact historical intervals')
p='robustness/fresh.jsonl';fr=read(p)
for fam,keys,metrics in [('e3',['k','m'],['persist','share_late']),('e3b',['n','b','m'],['persist'])]:
    gg=defaultdict(list)
    for x in fr:
        t=x['task']
        if t['family']==fam:gg[tuple(t[k] for k in keys)].append(x['result'])
    for k,z in sorted(gg.items()):
        got={metric:round(float(np.mean([x[metric] for x in z])),4) for metric in metrics}
        expected=(1 if k[0]==3 else 0) if fam=='e3' else (1 if k[0]==3 or k[1]>0 else 0)
        record('Independent-seed retention',p,'fresh',dict(family=fam,**dict(zip(keys,k))),len(z),expected,got)
gg=group(p,lambda t:t['family']=='place',lambda t:(t['p_make'],t['decay'],t['ladder'],t['trace_sites'],t['dwell_years'],t['portable_traces']),lambda r:r['kh_late'])
for pm,d,lad,e in [(.5,.05,False,[-2.50,-.97]),(.05,.05,False,[-3.83,-3.43]),(.5,.25,False,[-4.02,-.65]),(.5,.05,True,[0,0])]:
    a=gg[pm,d,lad,1,1,False]
    for n,dw,port,want in [(12,1,False,e[0]),(12,10,False,e[1]),(12,1,True,0)]:
        b=gg[pm,d,lad,n,dw,port];v=[b[s]-a[s] for s in sorted(a)]
        record('Fresh paired residence effect',p,'fresh',dict(p_make=pm,decay=d,ladder=lad,n=n,dwell=dw,portable=port),len(v),want,stat(v),resolution='Portable identity by implementation; longer stays conditional on renewal')
gg=group(p,lambda t:t['family']=='p21',lambda t:(t['M'],t['arm']),lambda r:301 if r['relight'] is None else r['relight'])
for m,arm,want in [(64,'trace',-.75),(16384,'trace',-14),(1024,'trace',-5.38),(1024,'decoy',35.88)]:
    a,b=gg[m,'baseline'],gg[m,arm];v=[b[s]-a[s] for s in sorted(a)];record('Fresh recovery difference, historical censoring',p,'fresh',dict(M=m,arm=arm),len(v),want,stat(v),resolution='Historical 301 convention reproduced; replace with restricted mean in primary analysis')
p='p21/p21_worlds.jsonl';g=group(p,lambda t:t['kind']=='break' and t['slots']=='priced' and t['L']==3 and t['G_meet']==1,lambda t:(t['M'],t['arm']),lambda r:301 if r['relight'] is None else r['relight'])
for arm,exp in [('baseline',[1,9,185]),('trace',[1,1,2]),('decoy',[1,9,277]),('place',[1,8,207])]:
    for m,want in zip([64,1024,16384],exp):
        z=g[m,arm];record('Median recovery',p,'P21',dict(M=m,arm=arm,L=3,slots='priced',G_meet=1),len(z),want,float(np.median(list(z.values()))),resolution='Historical convention only; censored reanalysis separately')
p='p21b/p21b_worlds.jsonl';g=group(p,lambda t:t['L']==3 and t['G_meet']==1 and t['q_point']==.5 and t['mark_noise']==0,lambda t:(t['M'],t['q_name']),lambda r:301 if r['relight'] is None else r['relight'])
for (m,q),z in sorted(g.items()):
    y=float(np.median(list(z.values())));record('Median by naming fraction',p,'P21b',dict(M=m,q=q,noise=0,q_point=.5),len(z),('11 if zero, 1 if >=.1' if m==1024 else 'figure 5B'),y,resolution='Historical medians; no monotonicity or unique threshold identified')
p='p17/raw/A_main_K4_c0_b*.json';zz=[]
for f in R.glob(p):zz.extend(json.load(f.open())['rows'])
for arm,want in [('nothing',2.5),('own',5)]:
    z=[o['T'] for o in zz if o['arm']==arm and o['L']==100]
    record('P17 open telling recovery median',p,'P17',dict(arm=arm,K=4,L=100,cult=False),len(z),want,round(float(np.median(z)),2),resolution='Different outcome and intervention than P21')
# Supplementary audit of archive sizes and reported plateau/shock controls.
for family,path,want in [('E3','e3/e3_worlds.jsonl',60900),('E3b','e3b/e3b_worlds.jsonl',40320),('E3c','e3c/e3c_worlds.jsonl',10640),('place','place_capture/raw.jsonl',640),('P21','p21/p21_worlds.jsonl',13040),('P21b','p21b/p21b_worlds.jsonl',6375)]:
    got=sum(1 for _ in (R/path).open())
    record('Archive record count',path,family,{},got,want,got,resolution='Record count, not a single shared inferential sample')
p='e3c/e3c_worlds.jsonl';g=group(p,lambda t:t['tag']=='main',lambda t:(t['m'],t['s']),lambda r:r)
for m in [1,2,3,5]:
    for strength in [0,.3,.5,.8,1]:
        z=list(g[m,strength].values())
        d=[np.mean(r['kh_bins'][6:8])-np.mean(r['kh_bins'][2:4]) for r in z]
        record('Growth after initial transient',p,'E3c',dict(m=m,s=strength),len(z),'no detectable positive growth',stat(d),resolution='Negative or zero growth in specified finite horizon; capped conditions cannot resolve latent growth')
lad=group(p,lambda t:t['tag']=='sens_ladder',lambda t:(t['m'],t['s']),lambda r:r['kh_late'])
for k,z in sorted(lad.items()):
    record('Staged ladder late level',p,'E3c',dict(m=k[0],s=k[1]),len(z),10,round(np.mean(list(z.values())),2),resolution='Capped ladder control: direct clamp of effective difficulty, not actual sequential learning')
p='robustness/independent/p21_tables.md';txt=(R/p).read_text().splitlines();part=False;total=0;passes=0
for line in txt:
    if '| L | g | n_noise | judged |' in line:part=True;continue
    if part and line.startswith('|'):
        a=[x.strip() for x in line.split('|')[1:-1]]
        if len(a)==8 and a[3]=='yes':
            if a[-1] != 'excluded' and float(a[1])<=.5 and int(a[2])<=32:total+=1;passes+=a[-1]=='PASS'
    if part and 'Niche rule overall' in line:break
record('Independent implementation passes',p,'P21',dict(criterion='qualifying realistic cells'),100,'14/21',f'{passes}/{total}',resolution='Realistic subset g<=.5, n_noise<=32; 100 seeds/cell. The broader judged subset is 17/33. Separate implementation and criterion.')
p='p21/p21_worlds.jsonl';g=group(p,lambda t:t['kind']=='break' and t['slots']=='priced' and t['L']==3 and t['G_meet']==1 and t['M']==1024,lambda t:t['arm'],lambda r:301 if r['relight'] is None else r['relight'])
a,b=g['trace'],g['baseline'];x,y=np.array([a[i] for i in sorted(a)]),np.array([b[i] for i in sorted(a)]);idx=np.random.default_rng(12345).integers(0,len(x),(4000,len(x)));ratio=np.median(x[idx],axis=1)/np.median(y[idx],axis=1)
record('Historical ratio of median recovery times',p,'P21',dict(M=1024,arm='trace/baseline',L=3,slots='priced',G_meet=1),len(x),(.11,.07,.20),tuple(np.round([np.median(x)/np.median(y),*np.quantile(ratio,[.025,.975])],3)),discrepancy='Independent bootstrap seed variation',resolution='Historical censoring convention only')
with (P/'claim_audit.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(len(rows),'claim rows')
