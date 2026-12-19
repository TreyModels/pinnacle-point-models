"""Predict held-out cells before opening holdout results, then score; render figures."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from model import age_budget,lifetime_probability,meanfield
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent; OUT=ROOT.parent/'results'/'acquisition'; FIG=ROOT.parent/'figures'; FIG.mkdir(exist_ok=True)

def aggregate(phase):
    rows=[]
    with (OUT/(phase+'.jsonl')).open() as fh:
        for line in fh:
            x=json.loads(line);rows.append(dict(x['config'],seed=x['seed'],**x['result']))
    df=pd.DataFrame(rows)
    return df,df.groupby('cell',sort=True).agg(persist=('persist','mean'),late=('late','mean'),n=('persist','size'),acq_time=('acq_time_conditional','mean'),acquired=('acquired','mean'),births=('births','mean'),abandoned=('abandoned','mean'),unmet_demand=('unmet_demand','sum'),teaching_demand=('teaching_demand','sum')).reset_index()

def features(c):
    S=c['V']**c['k'];H=age_budget(c['k'],c['A'],c['f'],c['W']);A=c['A'];m=c['m'];L=c['L'];q=np.exp(-1/L)
    p,ta=lifetime_probability(S,H,A,m,L);p0,_=lifetime_probability(S,H,A,1,L)
    # Nonlinear occupancy closure: starting from established skilled holders.
    p_hi,a_hi,cv_hi,p_lo,a_lo,cv_lo=meanfield(S,H,A,m,L,c['cap'])
    D=np.log2(S/max(1,A*m*min(H,L)))
    return c|dict(S=S,H=H,D=D,p_all=p,p_solo=p0,p_mf=p_hi,a_mf=a_hi,p_from_empty=p_lo,a_from_empty=a_lo,converged=int(cv_hi and cv_lo),pred_time_conditional=ta)

def sigmoid(x):return 1/(1+np.exp(-np.clip(x,-40,40)))
def logit(x):return np.log(np.clip(x,1e-8,1-1e-8)/(1-np.clip(x,1e-8,1-1e-8)))
def matrix(d,k):
    if k=='steps':return np.asarray(d[['k']],float)
    if k=='teaching':return np.log(np.asarray(d[['m']],float))
    if k=='population':return np.log(np.asarray(d[['N']],float))
    if k=='D':return np.asarray(d[['D']],float)
    if k=='p_all':return logit(np.asarray(d[['p_all']],float))
    if k=='meanfield':return logit(np.asarray(d[['p_mf']],float))
    if k=='meanfield_N':return np.column_stack([logit(d.p_mf),np.log(d.N)])
    if k=='additive':return np.column_stack([d.k,np.log(d.V),np.log(d.m),np.log(d.A),d.f,np.log(d.W),np.log(d.N),np.log(d.L),np.log(d.cap)])
    raise ValueError(k)
MODELS=['steps','teaching','population','D','p_all','meanfield','meanfield_N','additive']

def fit(X,y,n):
    y=np.asarray(y,float);n=np.asarray(n,float)

    mu=X.mean(axis=0);scale=np.maximum(X.std(axis=0),1e-10);X=np.column_stack([np.ones(len(X)),(X-mu)/scale]); beta=np.zeros(X.shape[1]);ridge=np.eye(len(beta))*1.;ridge[0,0]=1e-8
    for i in range(100):
        p=sigmoid(X@beta);w=np.maximum(p*(1-p)*n,1e-10);g=X.T@(n*(y-p))-ridge@beta;h=(X.T*w)@X+ridge
        step=np.linalg.solve(h,g);beta+=np.clip(step,-3,3)
        if np.linalg.norm(step)<1e-8:break
    return dict(mu=mu.tolist(),scale=scale.tolist(),beta=beta.tolist())

def predict(X,fit):
    X=np.column_stack([np.ones(len(X)),(X-fit['mu'])/fit['scale']]);return sigmoid(X@fit['beta'])

def train():
    design=json.loads((OUT/'design.json').read_text()); n=len(design['screen']);_,s=aggregate('screen'); assert len(s)==n and (s.n==24).all()
    train=pd.DataFrame([features(c) for c in design['screen']]).merge(s,on='cell')
    test=pd.DataFrame([features(c) for c in design['holdout']]);fits={}
    for m in MODELS:
        fits[m]=fit(matrix(train,m),train.persist,train.n)
        train['pred_'+m]=predict(matrix(train,m),fits[m]);test['pred_'+m]=predict(matrix(test,m),fits[m])
    train.to_csv(OUT/'training_predictions.csv',index=False);test.to_csv(OUT/'heldout_predictions.csv',index=False)
    (OUT/'prediction_model.json').write_text(json.dumps(fits,indent=2));print('predictions sealed',hashlib.sha256((OUT/'heldout_predictions.csv').read_bytes()).hexdigest())

def ci_binom(n,x):
    p=x/n;z=1.96;den=1+z*z/n;ctr=(p+z*z/(2*n))/den;hw=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den;return max(0,ctr-hw),min(1,ctr+hw)

def score():
    h=pd.read_csv(OUT/'heldout_predictions.csv');raw,s=aggregate('holdout');d=h.merge(s,on='cell');d.to_csv(OUT/'heldout_scored.csv',index=False)
    metrics=[]
    for m in MODELS:
        pred=d['pred_'+m];p=d.persist;err=((p-pred)**2+p*(1-p)).mean();rmse=np.sqrt(np.mean((p-pred)**2));metrics.append(dict(model=m,world_brier=err,cell_rmse=rmse,mean_prediction=pred.mean(),mean_observed=p.mean(),bias=(pred-p).mean()))
    for m in ('p_all','p_solo','p_mf'):
        metrics.append(dict(model=m+'_late_direct',world_brier=np.nan,cell_rmse=np.sqrt(np.mean((d[m]-d.late)**2)),mean_prediction=d[m].mean(),mean_observed=d.late.mean(),bias=(d[m]-d.late).mean()))
    pd.DataFrame(metrics).to_csv(OUT/'prediction_metrics.csv',index=False)
    cal=[]
    for m in MODELS:
        for b,g in d.groupby(pd.cut(d['pred_'+m],[-.001,.2,.4,.6,.8,1.001])):
            if len(g):cal.append(dict(model=m,bin=str(b),cells=len(g),pred=g['pred_'+m].mean(),obs=g.persist.mean()))
    pd.DataFrame(cal).to_csv(OUT/'calibration.csv',index=False)
    print(pd.DataFrame(metrics).to_string(index=False))


def isolated():
    rng=np.random.default_rng(110001); rows=[]
    for k,V,A,m,L,W,f in [(3,5,12,1,45,5,1),(5,5,12,25,45,5,1),(8,5,12,100,45,5,1),(3,3,6,1,15,2,4),(6,3,48,25,90,20,0),(1,2,3,2,10,1,1),(12,10,48,1000,15,20,4)]:
        S=V**k;H=age_budget(k,A,f,W);q=np.exp(-1/L)
        for mode in ['speed','replacement','multiple']:
            n=100000
            life=rng.geometric(1-q,n);u=rng.random(n)
            if mode=='speed':rank=np.floor(u*S)+1
            elif mode=='replacement':rank=np.floor(np.log1p(-u)/np.log1p(-1/S))+1
            else:
                # Draw first-success rank using sequential population counts in inversion.
                lo=np.ones(n,dtype=np.int64);hi=np.full(n,S,dtype=np.int64)
                while (lo<hi).any():
                    mid=(lo+hi)//2;surv=np.ones(n)
                    for j in range(min(3,S)):surv*=np.maximum(0,(S-mid-j)/(S-j))
                    left=1-surv>=u; hi=np.where(left,mid,hi);lo=np.where(left,lo,mid+1)
                rank=lo
            t=np.ceil(rank/(A*m));acq=t<=np.minimum(life,H)
            p,time=lifetime_probability(S,H,A,m,L,mode)
            obs=acq.mean();se=np.sqrt(max(p*(1-p),1/n)/n)
            rows.append(dict(k=k,V=V,A=A,m=m,L=L,W=W,f=f,mode=mode,n=n,predicted=p,observed=obs,z=(obs-p)/se,mean_time_pred=time,mean_time_observed=t[acq].mean() if acq.any() else None,H=H))
    pd.DataFrame(rows).to_csv(OUT/'isolated_validation.csv',index=False);print('max abs z',max(abs(r['z']) for r in rows))

def plot():
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':160})
    h=pd.read_csv(OUT/'heldout_scored.csv');tr=pd.read_csv(OUT/'training_predictions.csv');metrics=pd.read_csv(OUT/'prediction_metrics.csv');design=json.loads((OUT/'design.json').read_text());_,f=aggregate('focal');f=pd.DataFrame(design['focal']).merge(f,on='cell');f.to_csv(OUT/'focal_summary.csv',index=False)
    fig,ax=plt.subplots(2,2,figsize=(9,7),layout='constrained')
    for V,col in [(3,'#0571b0'),(5,'#ca0020')]:
        d=f.query('V==@V')
        for k,g in d.groupby('k'):
            ax[0,0].plot(g.m,g.persist,marker='o',color=col,alpha=.7,label=f'V={V}' if k==3 else None)
    ax[0,0].set(xscale='log',xlabel='Teaching multiplier',ylabel='Persistence frequency',title='A  Teaching and opacity');ax[0,0].legend()
    for label,col in [('p_all','#777777'),('p_mf','#0571b0')]:
        ax[0,1].scatter(h[label],h.late,label=label,s=19,alpha=.7,color=col)
    ax[0,1].plot([0,1],[0,1],ls='--',c='black');ax[0,1].set(xlabel='Analytical expected prevalence',ylabel='Observed late prevalence',title='B  Held-out competence');ax[0,1].legend()
    ax[1,0].scatter(h.pred_meanfield_N,h.persist,c='#0571b0',alpha=.65,s=20);ax[1,0].plot([0,1],[0,1],ls='--',c='black');ax[1,0].set(xlabel='Fitted mean-field + population',ylabel='Observed persistence',title='C  Held-out persistence')
    m=metrics[metrics.model.isin(MODELS)].sort_values('world_brier');ax[1,1].barh(m.model,m.world_brier,color='#829ab1');ax[1,1].invert_yaxis();ax[1,1].set(xlabel='Brier score (lower is better)',title='D  Predictive competitors')
    for ext in ['png','pdf','svg']:fig.savefig(FIG/f'acquisition_boundary.{ext}',dpi=300)
    plt.close(fig)
    _,pol=aggregate('policies');pol=pd.DataFrame(design['policies']).merge(pol,on='cell');pol.to_csv(OUT/'policy_summary.csv',index=False)
    _,reuse=aggregate('reuse');reuse=pd.DataFrame(design['reuse']).merge(reuse,on='cell');reuse.to_csv(OUT/'reuse_summary.csv',index=False)
    fig,ax=plt.subplots(1,2,figsize=(9,4),layout='constrained');piv=pol.pivot(index='scenario',columns='policy',values='late')
    for i,key in enumerate(['speed','replacement','identify','eliminate','stages','multiple']):
        v=piv[key]-piv.speed
        ax[0].scatter(np.full(len(v),i)+np.linspace(-.14,.14,len(v)),v,s=12,alpha=.65,color='#0571b0');ax[0].scatter(i,v.mean(),s=60,color='#ca0020')
    ax[0].set(xticks=range(6),xticklabels=['Speed','Replace','Identify','Eliminate','Stages','Multiple'],ylabel='Late competence minus speed',title='A  Alternative feedback policies');ax[0].tick_params(axis='x',rotation=35);ax[0].axhline(0,c='black',lw=.8)
    r=reuse.pivot(index='scenario',columns='policy',values='late');ax[1].scatter(r.speed,r.reuse,c='#0571b0');ax[1].plot([0,1],[0,1],ls='--',c='black');ax[1].set(xlabel='Speed multiplier $5^r$',ylabel='Reuse of $r$ steps',title='B  Teaching versus reusable skill')
    for ext in ['png','pdf','svg']:fig.savefig(FIG/f'acquisition_policies.{ext}',dpi=300)
    plt.close(fig)

if __name__=='__main__':globals()[sys.argv[1]]()
