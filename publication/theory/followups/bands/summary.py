exec(open('table.py').read().split('print(len')[0])
assert len(d)==22200
d.columns=['People','Seed','Support','Learning']+[a+b for a in ['Availability last 500 years','Uninterrupted 1000 years','Uninterrupted last 500 years'] for b in [' original rule',' pooled',' adult original rule',' adult pooled']]
d.Support=d.Support.map({0:'No extra practice',1:'Free practice',2:'Practice costs teaching time'})
d.Learning=d.Learning.map({'G':'Sequential generalists','S':'Assigned specialists','P1':'Flexible one skill'})
d.groupby(['People','Learning','Support']).mean().drop(columns='Seed').mul(100).round(4).to_csv('Percentages.csv')
d.sort_values(['People','Learning','Support','Seed']).to_csv('Runs.csv',index=False)
