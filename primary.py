"""Export primary estimates and link them to the clinical consolidation."""
import pandas as pd, numpy as np
from pathlib import Path
from sklearn.metrics import adjusted_rand_score
from statsmodels.stats.multitest import multipletests
R=Path('results')
a=pd.read_csv(R/'raw_assignments.csv')
c=pd.read_csv(R/'assignments.csv')
labels=pd.read_csv('labels.csv').set_index('topic')
r=pd.read_csv(R/'raw_trends.csv').set_index('topic')
s=pd.read_csv(R/'trends.csv').set_index('topic')
assert a.pmid.equals(c.pmid) and a.topic.equals(c.raw_topic)
mapping=c[c.topic>=0].groupby('raw_topic').pre_review_topic.unique()
assert all(len(v)==1 for v in mapping)
r['clinical_id']=mapping.map(lambda v:v[0])
r['label']=r.clinical_id.map(labels.label)
r.loc[0,'label']='Fracture reduction and fixation'
r.loc[9,'label']='Fracture care, casting and radiation exposure'
r['clinical_label']=r.clinical_id.map(labels.label)
r['clinical_class']=r.clinical_id.map(s['class'])
r['label']=pd.read_csv('data/primary_labels.csv').set_index('topic').label
r.loc[r.clinical_id==31,'clinical_label']='Dissolved after review (see article crosswalk)'
r.loc[r.clinical_id==31,'clinical_id']=np.nan
assert np.allclose(multipletests(r.p,method='fdr_bh')[1],r.q)
assert len(r)==40 and r['class'].value_counts().to_dict()=={'Stable':28,'Cold':8,'Emerging':4}
assert (r['class']==r.nb_class).sum()==37
assert (r.q_n50<.05).sum()==6 and r.q_n50.count()==16
z=pd.read_csv(R/'sensitivity_assignments.csv')
assert z.pmid.equals(a.pmid) and z.s42_k10_m20.equals(a.topic)
for seed in [7,2024]:
 t=pd.crosstab(a.topic,z[f's{seed}_k10_m20'])
 sim=t.div(t.sum(axis=1).values[:,None]+t.sum().values[None,:]-t)
 r[f'jaccard_seed_{seed}']=sim.loc[sim.index>=0,sim.columns>=0].max(axis=1)
r.reset_index()[['topic','label','n','slope','low','high','p','q','class','recent','nb_class','q_nb','q_curve','q_n50','jaccard_seed_7','jaccard_seed_2024','clinical_id','clinical_label','clinical_class','keywords']].to_csv('data/Supplementary_Table_S2_JPO_primary_topics.csv',index=False)
matches=[]
for key in z.columns[3:]:
 t=pd.crosstab(a.topic,z[key])
 sim=t.div(t.sum(axis=1).values[:,None]+t.sum().values[None,:]-t)
 sim=sim.loc[sim.index>=0,sim.columns>=0]
 shares=pd.crosstab(z.year,z[key],normalize='index')*100
 for i,j in sim.idxmax(axis=1).items():
  score=sim.at[i,j]
  slope=np.polyfit(shares.index,shares[j],1)[0] if score>0 else np.nan
  matches.append(dict(topic=i,configuration=key,match=j if score else np.nan,jaccard=score,alternative_slope=slope,primary_slope=r.at[i,'slope']))
pd.DataFrame(matches).to_csv(R/'primary_matches.csv',index=False)
print(r.groupby('class').n.agg(['size','sum']))
