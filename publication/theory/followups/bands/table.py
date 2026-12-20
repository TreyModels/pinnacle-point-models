import pandas as pd,glob
d=pd.concat(pd.read_csv(f,header=None) for f in glob.glob('n*.csv'))
print(len(d))
for n,x in d.groupby(0):
 print(n,*[list((x[x[3]==k].groupby(2)[i].mean()*100).round(3)) for k,i in [('S',5),('S',9),('S',11),('G',9),('G',5)]])
import numpy as np
for n in [25,30,35,40,50]:
 x=d[d[0]==n]
 for j in [5,7,9,11]:
  a=x[x[3]=='S'].pivot(index=1,columns=2,values=j)-x[x[3]=='G'].pivot(index=1,columns=2,values=j)
  print(n,j,(100*a.mean()).round(2).tolist(),(196*a.sem()).round(2).tolist())
