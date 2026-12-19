"""Audit earlier dispersal and ancestry approximations using saved route CSV and summary."""
from pathlib import Path
import ast, itertools, json, sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results/robustness'; OOA=Path(sys.argv[1]); DATA=OOA/'results'
source=ast.parse((OOA/'code/erectus.py').read_text())
present=next(ast.literal_eval(n.value) for n in source.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='PRESENT' for t in n.targets))
df=pd.read_csv(DATA/'erectus_runs.csv'); rows=[]
for strategy,cross in itertools.product(('coastal','terrestrial','mixed'),('walk','raft','canoe')):
    pref=f'{strategy}|{cross}|'; absent=[c.removeprefix(pref) for c in df.columns if c.startswith(pref+'NOT ')]
    for shift in (-50000,0,50000):
        for remove_present in (None,*present):
            for remove_absent in (None,'NOT Japan (Honshu)','all weak controls'):
                present_ok=np.logical_and.reduce([df[pref+n]>=vals[2]+shift for n,vals in present.items() if n!=remove_present])
                absent_ok=np.logical_and.reduce([df[pref+n]==-np.inf for n in absent if n!=remove_absent and (remove_absent!='all weak controls' or 'Sahul' in n)])
                hits=present_ok&absent_ok
                rows.append(dict(strategy=strategy,cross=cross,age_shift_years=shift,drop_present=remove_present,drop_absent=remove_absent,n=len(df),pass_count=int(hits.sum()),pass_share=hits.mean()))
pd.DataFrame(rows).to_csv(OUT/'ooa_erectus_sensitivity.csv',index=False)
g=json.loads((DATA/'gen.json').read_text()); rows=[]
for pair,pops in g['ghost_cells'].items():
    for target,n in pops.items():
        for multiplier,goal in itertools.product((.5,1.,2.),(.01,.02,.05)):
            rows.append(dict(pair=pair,population=target,archived_median_cells=n,multiplier=multiplier,goal=goal,compatible_per_cell_admixture=1-(1-goal)**(1/(n*multiplier)) if n else np.nan))
pd.DataFrame(rows).to_csv(OUT/'ooa_ancestry_sensitivity.csv',index=False)
