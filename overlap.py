"""Exploratory best-match overlap and trend direction across alternative fits."""
import pandas as pd,numpy as np
from collect import R
z=pd.read_csv(R/'sensitivity_assignments.csv')
assert z.shape[1]==12
ref=z.s42_k10_m20
rows=[]
for k in z.columns[3:]:
 ct=pd.crosstab(ref,z[k])
 sim=ct.div(ct.sum(axis=1).values[:,None]+ct.sum().values[None,:]-ct)
 sim=sim.loc[sim.index>=0,sim.columns>=0]
 shares=pd.crosstab(z.year,z[k],normalize='index')*100
 for i,j in sim.idxmax(axis=1).items():
  rows.append(dict(topic=i,configuration=k,match=j,jaccard=sim.at[i,j],alternative_slope=np.polyfit(shares.index,shares[j],1)[0]))
a=pd.DataFrame(rows).merge(pd.read_csv(R/'trends.csv')[['topic','slope']])
a.loc[a.jaccard==0,['match','alternative_slope']]=np.nan
a['concordant']=a.slope*a.alternative_slope>0
a['concordant']=a.concordant.where(a.jaccard>0)
a.to_csv(R/'alternative_matches.csv',index=False)
print(a.groupby('topic').agg({'jaccard':['min','median'],'concordant':'sum'}).loc[[1,9,7,2,4,5,35,0,31,43,21,29]].round(3))
