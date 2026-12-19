"""Retrospective zero-refit transport of acquisition D fit to independent residence family.
Acquisition training model was locked before A outcomes; residence comparison is exploratory.
D differs in final observation window and trace feedback, so compares structural transport rather than a common calibrated estimand.
"""
import csv,json, numpy as np
from analyze import OUT, P, nominal, cells, save_rows
m=json.loads((P/'results/acquisition/prediction_model.json').read_text())['D']
rows=[]
for c in cells('screen'):
    if c['cell']%5:continue
    t,D=nominal(c); logit=m['beta'][0]+m['beta'][1]*(D-m['mu'][0])/m['scale'][0];pr=1/(1+np.exp(-np.clip(logit,-40,40)))
    rows.append(dict(cell=c['cell'],D=D,trace_prior=t,pred=float(pr),observed=c['retain'],n=c['n']))
save_rows(rows,OUT/'cross_family_transport.csv')
p=np.array([r['pred'] for r in rows]);y=np.array([r['observed'] for r in rows]);print('n',len(rows),'RMSE',np.sqrt(np.mean((y-p)**2)),'Brier',np.mean(y*(1-p)**2+(1-y)*p*p),'bias',np.mean(p-y))
