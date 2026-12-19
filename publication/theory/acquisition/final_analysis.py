"""Paired-world summaries, boundary figure, artifact manifest."""
import json,hashlib,sys
from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from analyze import OUT,FIG,aggregate

def paired(phase,key,baseline,comparisons):
    raw,s=aggregate(phase);designfile='amendment_design.json' if phase in ['feedback','refine','archive'] else 'design.json';d=pd.DataFrame(json.loads((OUT/designfile).read_text())[phase]);raw=raw.merge(d[['cell','scenario']],on='cell',suffixes=('','_design'));scen='scenario' if 'scenario' in raw else 'scenario_design';pairs=[];rows=[]
    rng=np.random.default_rng(77291)
    for arm in comparisons:
        for outcome in ('late','persist','abandoned'):
            p=raw.pivot(index=[scen,'seed'],columns='policy',values=outcome)
            dif=(p[arm]-p[baseline]).unstack().to_numpy();n=dif.shape[1];vs=dif.mean(axis=0);b=rng.choice(vs,size=(10000,n),replace=True).mean(axis=1)
            rows.append(dict(phase=phase,comparison=arm,baseline=baseline,outcome=outcome,scenarios=dif.shape[0],seeds=n,mean_difference=dif.mean(),lower=np.percentile(b,2.5),upper=np.percentile(b,97.5),positive_cells=int((dif.mean(axis=1)>0).sum()),negative_cells=int((dif.mean(axis=1)<0).sum())))
    return rows

def main():
    rows=paired('policies','policy','speed',['replacement','identify','eliminate','stages','multiple'])+paired('reuse','policy','speed',['reuse'])+paired('feedback','policy','speed',['feedback']);pd.DataFrame(rows).to_csv(OUT/'paired_policy_contrasts.csv',index=False);print(pd.DataFrame(rows).query("outcome=='late'").to_string(index=False))
    a=pd.read_csv(OUT/'refinement_summary.csv');th=pd.read_csv(OUT/'thresholds.csv');plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':160});fig,ax=plt.subplots(1,2,figsize=(8,3.7),layout='constrained');colors=plt.cm.viridis(np.linspace(.1,.9,7));
    for col,((V,k),g) in zip(colors,a.groupby(['V','k'])):
        g=g.sort_values('ratio');ax[0].plot(g.ratio,g.persist,marker='o',ms=3,c=col,label=f'V={V}, k={k}');ax[0].fill_between(g.ratio,g.lower,g.upper,color=col,alpha=.08)
    ax[0].axhline(.5,c='#666',ls=':');ax[0].axhline(.9,c='#666',ls=':');ax[0].axvline(1,c='#666',ls='--');ax[0].set(xlabel='Teaching / exact individual 50% boundary',ylabel='Strict retention frequency',ylim=(0,1.05),title='A   Scaling near the boundary');ax[0].legend(fontsize=8,ncol=2,loc='lower right')
    xx=np.arange(len(th));labels=[f"{c.V:.0f}, {c.k:.0f}" for _,c in th.iterrows()];ax[1].errorbar(xx-.07,th.p50/th.bound,yerr=[(th.p50-th.p50_low_grid)/th.bound,(th.p50_high_grid-th.p50)/th.bound],fmt='o',capsize=3,label='50% population retention');ax[1].errorbar(xx+.07,th.p90/th.bound,yerr=[(th.p90-th.p90_low_grid)/th.bound,(th.p90_high_grid-th.p90)/th.bound],fmt='s',capsize=3,label='90% population retention');ax[1].axhline(1,c='#666',ls='--');ax[1].set(xticks=xx,xticklabels=labels,ylabel='Population / individual boundary',xlabel='Branching factor, operation count',title='B   Population boundary estimates',ylim=(.93,1.17));ax[1].legend(fontsize=8)
    for ext in ('png','pdf','svg'):fig.savefig(FIG/f'acquisition_refinement.{ext}',dpi=300)
    plt.close(fig)
    manifest=[]
    for file in sorted(OUT.glob('*')):
        if file.name=='manifest.json' or not file.is_file():continue
        sha=hashlib.sha256(file.read_bytes()).hexdigest()
        manifest.append(dict(file=str(file.relative_to(OUT.parent.parent)),bytes=file.stat().st_size,sha256=sha,rows=sum(1 for _ in file.open()) if file.suffix=='.jsonl' else None))
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2))

if __name__=='__main__':main()
