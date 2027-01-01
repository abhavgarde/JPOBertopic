"""Apply the team's fracture-topic decision after the unsupervised fit."""
import pandas as pd, numpy as np, json, shutil
from collect import R,P
from model import make
from sklearn.metrics import silhouette_score
from sklearn.metrics.pairwise import cosine_similarity
import sys
if "--from-raw" not in sys.argv:
 for f in ['assignments','keywords','representatives','terms','trends','counts','shares','window_check']:
  shutil.copyfile(R/f'{f}.csv',R/f'raw_{f}.csv')
a=pd.read_csv(R/'raw_assignments.csv')
old=pd.read_csv('data/original_assignments.csv').set_index('pmid').topic.reindex(a.pmid).reset_index(drop=True)
assert old.notna().all()
ct=pd.crosstab(old,a.topic)
ct.to_csv(R/'old_to_refit.csv')
def match(t):
 table=pd.crosstab(old,t)
 j=table.div(table.sum(axis=1).values[:,None]+table.sum().values[None,:]-table)
 return j.loc[[0,10],j.columns>=0].idxmax(axis=1).tolist()
pair=match(a.topic)
assert pair==[0,9],pair
a['raw_topic']=a.topic
a.topic=a.topic.replace({9:0})-(a.topic>9).astype(int)
a['pre_review_topic']=a.topic
moves=pd.read_csv('data/clinical_moves.csv').set_index('pmid')
assert moves.index.is_unique and a.pmid.is_unique
assert a.set_index('pmid').loc[moves.index,'topic'].equals(moves.from_topic)
assert moves.to_topic.between(-1,38).all() and (moves.from_topic!=moves.to_topic).all()
a.topic=a.pmid.map(moves.to_topic).fillna(a.topic).astype(int)
a.rename(columns={'membership':'raw_membership'},inplace=True)
a.to_csv(R/'assignments.csv',index=False)
cross=a[['pmid','year','raw_topic','pre_review_topic','topic']].assign(original_topic=old)
cross.to_csv(R/'topic_crosswalk.csv',index=False)
d=pd.read_json(P/'corpus.jsonl',lines=True)
assert d.pmid.equals(a.pmid)
x=np.load(P/'complete.npy')
docs=pd.DataFrame({'Document':d.title+'. '+d.abstract,'Topic':a.topic,'ID':a.index})
m=make()
m.topics_=a.topic.tolist()
m._extract_topics(docs,embeddings=x)
names=[];terms=[];reps=[];centers=[]
for i,g in a[a.topic>=0].groupby('topic'):
 words=m.topic_representations_[i]
 names.append(dict(topic=i,n=len(g),keywords=' | '.join(w for w,v in words)))
 terms.extend(dict(topic=i,term=w,weight=v) for w,v in words)
 center=x[g.index].mean(0);centers.append(center)
 for j in g.index[np.argsort(-(x[g.index]@center))[:15]]:
  reps.append(dict(topic=i,pmid=a.pmid[j],year=a.year[j],url=f'https://pubmed.ncbi.nlm.nih.gov/{a.pmid[j]}/'))
for name,rows in [('keywords',names),('representatives',reps),('terms',terms)]:pd.DataFrame(rows).to_csv(R/f'{name}.csv',index=False)
np.save(P/'centers.npy',centers)
np.save(P/'similarity.npy',cosine_similarity(m.c_tf_idf_[-len(names):]))
keep=a.topic>=0
sil=silhouette_score(np.load(P/'projection.npy')[keep],a.topic[keep])
print(len(names),sil)
(R/'reported_metrics.json').write_text(json.dumps({'silhouette_5d':float(sil),'clusters_merged':pair}))
w=pd.read_csv(R/'raw_window_check.csv')
w['topic']=a.topic
w.to_csv(R/'window_check.csv',index=False)
