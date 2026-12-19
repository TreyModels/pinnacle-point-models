"""Post-review, retrospective comparison with transformed and quadratic regressions.
The A holdout is already known; no claim of prospective model selection.
"""
import numpy as np,pandas as pd
from analyze import fit,predict,OUT
tr=pd.read_csv(OUT/'training_predictions.csv');te=pd.read_csv(OUT/'heldout_scored.csv')
def X(d,mode):
 if mode=='constant':return np.zeros((len(d),0))
 a=np.column_stack([d.k*np.log2(d.V),np.log2(d.A),np.log2(d.m),np.log2(d.H),np.log2(d.L),np.log2(d.N),np.log2(d.cap)])
 if mode=='log_transformed':return a
 # Fixed quadratic features with no hyperparameter tuning.
 return np.column_stack([a]+[a[:,i]*a[:,j] for i in range(a.shape[1]) for j in range(i,a.shape[1])])
rows=[]
for m in ['constant','log_transformed','quadratic']:
 q=predict(X(te,m),fit(X(tr,m),tr.persist,tr.n));y=te.persist.to_numpy();rows.append(dict(model=m,brier=np.mean(y*(1-q)**2+(1-y)*q*q),rmse=np.sqrt(np.mean((q-y)**2)),bias=float(np.mean(q-y))))
pd.DataFrame(rows).to_csv(OUT/'reviewer_baseline_metrics.csv',index=False);print(rows)
