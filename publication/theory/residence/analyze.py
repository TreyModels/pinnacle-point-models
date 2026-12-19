"""Summaries, predictions and figure data from residence grid. Only training configurations fit models."""
import json, math, csv
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from model import trace_period
P=Path(__file__).resolve().parents[1]; OUT=P/'results/residence'; F=P/'figures'; F.mkdir(exist_ok=True)

def records(group):
    rows=[]
    for p in sorted(OUT.glob(group+'-*.jsonl')):
        for l in p.open():
            try:r=json.loads(l)
            except ValueError:continue
            if r.get('status')=='completed':rows.append(r)
    return rows

def cells(group):
    groups=defaultdict(list)
    for r in records(group):groups[r['cell']].append(r)
    rv=[]
    for i,rr in sorted(groups.items()):
        c=rr[0]['params'].copy();c.pop('seed')
        if len({r['params']['seed'] for r in rr})!=len(rr):raise RuntimeError('duplicate seed')
        keys=[k for k,v in rr[0]['result'].items() if isinstance(v,(bool,float,int)) and k!='diagnostic']
        vals={k:np.mean([r['result'][k] for r in rr if isinstance(r['result'].get(k),(bool,float,int))]) for k in keys}
        for k in ['late_fraction','retain','late_level','arrival','occupied','departure','cap_fraction','recovered','late_band1']:
            if k in vals:
                x=np.array([r['result'][k] for r in rr],float);n=len(x);vals[k+'_se']=float(np.std(x,ddof=1)/np.sqrt(n)) if n>1 else 0.
        rv.append(dict(group=group,cell=i,n=len(rr),**c,**{k:float(v) for k,v in vals.items()}))
    return rv

def save_rows(rows,out):
    if not rows:return
    ks=list(dict.fromkeys(k for r in rows for k in r))
    with out.open('w') as f:
        wr=csv.DictWriter(f,fieldnames=ks);wr.writeheader();wr.writerows(rows)

def nominal(c):
    d=c['dwell'];a=c.get('away',0);n=c['sites'];de=c['decay'];g=c['rho'];s=c['strength'];p=c.get('portability',0.)
    ar=(n-1)*d if not a else a
    local=trace_period(d,ar,g,de,0.,0.)[1]
    shared=trace_period(1,0,g,de,0.,0.)[1]
    t=(1-p)*local+p*shared
    # Recompute selected archive convention using fixed attempt cost: success precedes abandonment at floor(WB/c)+1.
    h=5*(1-s*t);B=12*c['m']*(min(45.,math.floor(100/(12*5*.2))+1))
    D=h*math.log2(5)-math.log2(B)
    return t,D

def features(c):
    t,D=nominal(c)
    return dict(D=D,trace=t,dwell=math.log2(c['dwell']),m=math.log2(c['m']),N=math.log2(c['N']),s=c['strength'],decay=c['decay'],renew=c['rho'],port=c['portability'],sites=math.log2(c['sites']))

def fit_logistic(X,y,w):
    X=np.column_stack((np.ones(len(X)),X));b=np.zeros(X.shape[1])
    reg=np.eye(len(b))*.1;reg[0,0]=1e-6
    for _ in range(100):
        p=1/(1+np.exp(-np.clip(X@b,-30,30)));g=X.T@(w*(y-p))-reg@b
        H=X.T@(X*(w*p*(1-p))[:,None])+reg
        step=np.linalg.solve(H,g);b+=np.clip(step,-2,2)
        if np.max(abs(step))<1e-7:break
    return b

def pred(X,b):return 1/(1+np.exp(-np.clip(np.column_stack((np.ones(len(X)),X))@b,-30,30)))

def predict_screen(cs):
    if len(cs)!=180 or any(c['n']!=(50 if c['cell']%5==0 else 25) for c in cs):print('screen incomplete');return
    train=[c for c in cs if c['cell']%5];test=[c for c in cs if c['cell']%5==0]
    specs={'constant':[],'teaching':['m'],'N':['N'],'dwell':['dwell'],'strength':['s'],'predicted_trace':['trace'],'rank_burden':['D'],'rank_N':['D','N'],'additive':['m','N','dwell','s','decay','renew','port','sites'],'rank_plus':['D','N','renew','dwell','sites']}
    y=np.array([c['retain'] for c in train]);w=np.array([c['n'] for c in train]);preds=[];coef=[]
    for name,ks in specs.items():
        X=np.array([[features(c)[k] for k in ks] for c in train]).reshape(len(train),len(ks));T=np.array([[features(c)[k] for k in ks] for c in test]).reshape(len(test),len(ks));b=fit_logistic(X,y,w);v=pred(T,b)
        coef.append(dict(model=name,features=ks,intercept=float(b[0]),coefficients=b[1:].tolist()))
        for c,q in zip(test,v):preds.append(dict(model=name,cell=c['cell'],predicted=float(q),D=nominal(c)[1],nominal_trace=nominal(c)[0]))
    # Persist blind predictions (coefficients from training only) before attaching outcomes/scores.
    save_rows(preds,OUT/'heldout_predictions.csv');(OUT/'predictor_coefficients.json').write_text(json.dumps(coef,indent=2))
    ymap={c['cell']:c['retain'] for c in test};metrics=[]
    for name in specs:
        p=np.array([r['predicted'] for r in preds if r['model']==name]);yy=np.array([ymap[r['cell']] for r in preds if r['model']==name]);pp=np.clip(p,1e-7,1-1e-7)
        metrics.append(dict(model=name,n=len(p),rmse=float(np.sqrt(np.mean((p-yy)**2))),mae=float(np.mean(abs(p-yy))),bias=float(np.mean(p-yy)),logloss=float(-np.mean(yy*np.log(pp)+(1-yy)*np.log(1-pp))),brier_world=float(np.mean(yy*(1-p)**2+(1-yy)*p*p))))
    for r in preds:r['observed']=ymap[r['cell']]
    save_rows(preds,OUT/'heldout_evaluation.csv');save_rows(metrics,OUT/'predictor_metrics.csv');print('Predictor metrics',metrics)
    fig,ax=plt.subplots(1,2,figsize=(9,3.6),layout='constrained')
    for model,col in [('rank_burden','#0072B2'),('additive','#D55E00')]:
        a=[r for r in preds if r['model']==model];ax[0].scatter([x['predicted'] for x in a],[x['observed'] for x in a],s=19,alpha=.65,label=model,color=col);ax[1].scatter([x['D'] for x in a],[x['observed']-x['predicted'] for x in a],s=19,alpha=.65,label=model,color=col)
    ax[0].plot([0,1],[0,1],':',color='black');ax[0].set(xlabel='Held-out predicted retention',ylabel='Observed retention')
    ax[1].axhline(0,color='black',ls=':');ax[1].set(xlabel='Rank burden (bits)',ylabel='Observed minus predicted');ax[0].legend(frameon=False);save_fig(fig,'residence_prediction')

def save_fig(fig,name):
    for ext in ['pdf','svg','png']:fig.savefig(F/f'{name}.{ext}',dpi=300,bbox_inches='tight')
    plt.close(fig)


def plotted_focal(cs):
    fig,axs=plt.subplots(2,4,figsize=(12,6),layout='constrained',sharex=True,sharey=True)
    dw=[1,2,3,5,10,20,40,80];ab=[1,5,20,80]
    rows=[]
    for j,(de,rho) in enumerate([(d,r) for d in [.05,.25] for r in [.05,.5]]):
        subset=[c for c in cs if c['decay']==de and c['rho']==rho]
        for i,key in enumerate(['late_fraction','arrival']):
            z=np.full((len(ab),len(dw)),np.nan)
            for c in subset:z[ab.index(c['away']),dw.index(c['dwell'])]=c[key]
            ax=axs[i,j];im=ax.imshow(z,origin='lower',extent=(-.5,7.5,-.5,3.5),vmin=0,vmax=1,cmap='viridis',aspect='auto');ax.set_xticks(range(8),dw,rotation=40);ax.set_yticks(range(4),ab)
            if i==0:ax.set_title(f'Loss {de:g} · renewal {rho:g}')
            if j==0:ax.set_ylabel(('Late skilled fraction' if i==0 else 'Trace arrival fraction')+'\nAbsence duration')
            if i==1:ax.set_xlabel('Residence duration')
    fig.colorbar(im,ax=axs.ravel().tolist(),label='Fraction',shrink=.8);save_fig(fig,'residence_surface')


def plot_rotation(cs):
    fig,axs=plt.subplots(1,3,figsize=(11,3.5),layout='constrained')
    for (de,rho),col,ls in zip(itertools.product([.05,.25],[.05,.5]),['#0072B2','#0072B2','#D55E00','#D55E00'],['--','-','--','-']):
        sub=sorted([x for x in cs if x['decay']==de and x['rho']==rho],key=lambda r:r['dwell'])
        for ax,key,lab in zip(axs,['arrival','occupied','late_fraction'],['Trace fraction upon arrival','Mean trace fraction during visit','Late skilled fraction']):
            x=[r['dwell'] for r in sub];y=[r[key] for r in sub];se=np.array([r[key+'_se'] for r in sub]);ax.errorbar(x,y,yerr=1.96*se,marker='o',ms=3,color=col,ls=ls,label=f'δ={de:g}, ρ={rho:g}');ax.set(xscale='log',xlabel='Residence duration',ylabel=lab,ylim=(-.03,1.03));ax.set_xticks([1,5,20,80],[1,5,20,80]);ax.spines[['top','right']].set_visible(False)
    axs[0].legend(frameon=False,fontsize=8);save_fig(fig,'residence_rotation')


def plot_ceiling(cs):
    fig,axs=plt.subplots(1,2,figsize=(8.5,3.5),layout='constrained')
    for (m,s),col in zip([(2,0),(2,.5),(2,.8),(3,.65)],['#333333','#0072B2','#D55E00','#009E73']):
        sub=[x for x in cs if x['m']==m and x['strength']==s and x.get('initial')==1 and not x.get('staged') and x['cell']<80]
        a=sorted([x for x in sub if x['years']==20000],key=lambda r:r['cap'])
        b=sorted([x for x in sub if x['cap']==160],key=lambda r:r['years'])
        for ax,r,xx,key in [(axs[0],a,'cap','late_level'),(axs[1],b,'years','late_level')]:
            if r:ax.errorbar([x[xx] for x in r],[x[key] for x in r],yerr=[1.96*x['late_level_se'] for x in r],marker='o',color=col,label=f'{m}×; s={s:g}',ms=4)
    axs[0].set(xlabel='Imposed recipe cap',ylabel='Mean late held level',xscale='log');axs[1].set(xlabel='Model horizon',ylabel='Mean late held level',xscale='log');axs[0].legend(frameon=False,fontsize=8);save_fig(fig,'ceiling_sensitivity')


def main():
    all_rows=[];groups=['focal','rotate','controls','ceilings','screen','nested_residence','diagnostic']
    for group in groups:
        cs=cells(group);all_rows+=cs;print(group,len(cs),sum(c['n'] for c in cs));save_rows(cs,OUT/f'{group}_cells.csv')
        if group=='screen' and cs:predict_screen(cs)
        elif group=='focal' and cs:plotted_focal(cs)
        elif group=='rotate' and cs:plot_rotation(cs)
        elif group=='ceilings' and cs:plot_ceiling(cs)
    save_rows(all_rows,OUT/'all_cells.csv')
    p=OUT/'occupancy.jsonl'
    if p.exists():
        r=[json.loads(x) for x in p.open()];preds=np.array([x['pred'] for x in r]);obs=np.array([x['observed'] for x in r]);print('Conditional trace recurrence RMSE',np.sqrt(((preds-obs)**2).mean(axis=0)))
        fig,ax=plt.subplots(figsize=(5,4),layout='constrained')
        for j,l in enumerate(['Arrival','During residence','Departure']):ax.scatter(preds[:,j],obs[:,j],label=l,alpha=.65,s=20)
        ax.plot([0,1],[0,1],color='#333333',ls=':');ax.set(xlabel='Analytical finite-cycle probability',ylabel='Observed fraction',xlim=(-.03,1.03),ylim=(-.03,1.03));ax.legend(frameon=False);save_fig(fig,'trace_recurrence')
if __name__=='__main__':
    import itertools
    main()
