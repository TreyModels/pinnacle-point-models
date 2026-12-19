"""Paired route sensitivity and site-clustered lithic reanalysis from archived inputs."""
import itertools
from pathlib import Path
import sys
from zipfile import ZipFile
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/robustness'
OOA=Path(sys.argv[1]); ARABIA=Path(sys.argv[2]); ZIP=Path(sys.argv[3])
sys.path.insert(0,str(ARABIA/'code'))
from arabia_explore import choice_grid, lithics


def proportion(x):
    x=np.asarray(x,float); rng=np.random.default_rng(3841)
    boot=x[rng.integers(0,len(x),(2000,len(x)))].mean(1)
    return dict(n=len(x),mean=x.mean(),lo=np.quantile(boot,.025),hi=np.quantile(boot,.975))


def route():
    base=OOA/'results'
    models=[('hand',base/'monte_carlo_runs.csv',''),('loveclim',base/'loveclim/monte_carlo_runs_loveclim.csv','ibs|'),('box matched',base/'loveclim/monte_carlo_runs_loveclim.csv','box|')]
    rows=[]
    for name,path,prefix in models:
        x=pd.read_csv(path)
        for scenario,g in x.groupby('scen'):
            strata=[('all',g)]
            for key in ('t0','c_adv','inland_frac'):
                strata += [(f'{key} Q{i+1}',v) for i,(_,v) in enumerate(g.groupby(pd.qcut(g[key],4,duplicates='drop'),observed=True))]
            for label,v in strata:
                cols=lambda strategy,site: v[prefix+strategy+'|'+site].to_numpy()
                C,T,M=(cols(k,'Sahul') for k in ('coastal','terrestrial','mixed'))
                for metric,vals in [('coastal wins',C>T),('both reach',np.isfinite(C)&np.isfinite(T)),('mixed wins',M>np.maximum(C,T))]:
                    rows.append(dict(model=name,scenario=scenario,stratum=label,metric=metric,**proportion(vals)))
                for strategy in ('coastal','terrestrial','mixed'):
                    ok=(cols(strategy,'Sulawesi (Maros / Muna)')>=67800)&(cols(strategy,'Lida Ajer (Sumatra)')>=63000)
                    nef=cols(strategy,'Nefud palaeolakes (N Arabia)')
                    for threshold in (None,65000,70000,75000):
                        valid=ok if threshold is None else ok&(nef>=threshold)
                        rows.append(dict(model=name,scenario=scenario,stratum=label,metric=f'{strategy} passes ({threshold})',**proportion(valid)))
    pd.DataFrame(rows).to_csv(OUT/'ooa_route_sensitivity.csv',index=False)


def lithic():
    with ZipFile(ZIP) as z:
        f=next(n for n in z.namelist() if n.endswith('/3_core_technology/Data/lithic_database_20260624b.csv'))
        data=pd.read_csv(z.open(f))
    data=data[data.Industry.isin(['Dhofar_Nubian','Mudayyan'])].copy()
    data['volume']=data.Max_Length*data.Max_Width*data.Thickness
    data=data[data.Condition.eq('complete')&data.volume.gt(0)]
    data['method']=data.Core_Type_Tern.map({'Lev_Nub':'preferential','bi':'recurrent','uni':'recurrent'})
    data.loc[~data.Art_Class.eq('core'),'method']=None
    data.loc[data.Art_Type.eq('Lev_product')&data.Tool_Type.eq('Levallois_blank'),'method']='blank'
    rng=np.random.default_rng(20261220); rows=[]
    for include in (False,True):
        d=data if include else data[~data.Site.isin(['TH505','TH571','TH584'])]
        for method,metric in itertools.product(('preferential','recurrent','blank'),('Max_Length','Geo_Mean','volume')):
            d1=d[d.method.eq(method)]
            groups=[d1[d1.Industry.eq(ind)] for ind in ('Dhofar_Nubian','Mudayyan')]
            sites=[g.groupby('Site')[metric].median().dropna().to_numpy() for g in groups]
            if min(map(len,sites))<2: continue
            a,b=sites
            pooled=groups[1][metric].median()/groups[0][metric].median()
            balanced=np.median(b)/np.median(a)
            boot=np.median(b[rng.integers(0,len(b),(10000,len(b)))],1)/np.median(a[rng.integers(0,len(a),(10000,len(a)))],1)
            drop=[np.median(b)/np.median(np.delete(a,i)) for i in range(len(a))]+[np.median(np.delete(b,i))/np.median(a) for i in range(len(b))]
            rows.append(dict(include_dated=include,method=method,metric=metric,early_sites=len(a),later_sites=len(b),pooled_ratio=pooled,balanced_ratio=balanced,bootstrap_lo=np.quantile(boot,.025),bootstrap_hi=np.quantile(boot,.975),leave_one_min=min(drop),leave_one_max=max(drop)))
    pd.DataFrame(rows).to_csv(OUT/'arabia_lithic_sensitivity.csv',index=False)
    orig=lithics(ZIP)
    parts=[]
    for definition in ('site_balanced_volume_proxy','pooled_median_volume_proxy','median_length_mm'):
        m=orig.copy(); m['site_balanced_volume_proxy']=m[definition]
        if definition=='median_length_mm': m['site_balanced_volume_proxy'] **= 3
        grid,_=choice_grid(m,draws=20000,seed=20261220); grid['proxy']=definition; parts.append(grid)
    pd.concat(parts).to_csv(OUT/'arabia_choice_sensitivity.csv',index=False)

if __name__=='__main__':
    route(); lithic()
