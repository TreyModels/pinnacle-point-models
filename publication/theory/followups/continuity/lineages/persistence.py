import pandas as pd
x=pd.read_csv('runs.csv')
x['no_missing_founder']=x.founder_absent==0
x['no_post_loss']=x.post_absent==0
x['annual_without_founder']= (x.continuity==1)&~x.no_missing_founder
x['annual_with_loss']=(x.continuity==1)&~x.no_post_loss
assert (x.no_missing_founder<=x.continuity).all()
print(x.groupby('arm')[['continuity','no_missing_founder','no_post_loss','annual_without_founder','annual_with_loss']].sum().to_string())
