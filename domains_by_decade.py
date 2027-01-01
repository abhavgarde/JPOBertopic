"""Descriptive clinical domain shares among assigned articles in each decade."""
from collect import R
import pandas as pd
a=pd.read_csv(R/'assignments.csv')
labels=pd.read_csv('labels.csv')
d=a.loc[a.topic>=0].merge(labels,on='topic',validate='many_to_one')
assert len(d)==2565 and d.domain.nunique()==13
d['period']=d.year.ge(2016).map({True:'2016–2025',False:'2006–2015'})
counts=d.groupby(['period','domain']).size().rename('articles').reset_index()
counts['assigned']=counts.groupby('period').articles.transform('sum')
counts['share_pct']=100*counts.articles/counts.assigned
counts.sort_values(['period','articles'],ascending=[True,False]).to_csv(R/'clinical_domains_by_decade.csv',index=False)
print(counts[counts.domain.isin(['Trauma','Practice and research','Spine','Limb deformity'])])
