from pathlib import Path
import pandas as pd,numpy as np,re
root=Path('.')
R=root/'results'
d=pd.read_json(root/'private/corpus.jsonl',lines=True)
a=pd.read_csv(R/'assignments.csv');assert (a.pmid==d.pmid).all()
x=np.load(root/'private/complete.npy')
r=pd.read_csv(R/'topic_summary.csv').set_index('topic')
d['topic']=a.topic
s=d.title+'. '+d.abstract
print('lengths',s.str.split().str.len().median(),d.words.median(),r.n.median())
m=s.str.contains(r'\b(?:machine[\s-]+learning|deep[\s-]+learning|neural[\s-]+networks?|artificial[\s-]+intelligence|large[\s-]+language[\s-]+models?|natural[\s-]+language[\s-]+processing)\b',case=False)
print('ml',m.sum(),d[m].year.value_counts().sort_index().to_dict(),d[m].topic.value_counts().head(7).to_dict())
print(r.query("q<.05").sort_values('slope',ascending=False)[['label','n','slope','q','recent']].round(5).to_string())
print('coherence',pd.read_csv(R/'coherence.csv').document_npmi.mean())
c=pd.read_csv(R/'counts.csv',index_col=0);c.columns=c.columns.astype(int)
for k in ['Emerging','Cold','Stable']:
 ids=r[r['class']==k].index
 print(k,[int(c.loc[j:j+3,ids].sum().sum()) for j in range(2006,2026,4)],r.loc[ids].n.sum())
d[m][['pmid','year','topic']].to_csv(R/'ml_mentions.csv',index=False)
z=pd.read_csv(R/'sensitivity_assignments.csv')
assert z.pmid.equals(a.pmid)
for seed in [7,2024]:
 col=f's{seed}_k10_m20'
 ct=pd.crosstab(a.topic,z[col])
 scores=ct.div(ct.sum(axis=1).values[:,None]+ct.sum().values[None,:]-ct).loc[r.index]
 scores=scores.loc[:,scores.columns>=0]
 r[f'j{seed}']=scores.max(axis=1)
 r[f'match{seed}']=scores.idxmax(axis=1).where(scores.max(axis=1)>0)
r[['label','j7','match7','j2024','match2024']].to_csv(R/'stability.csv')
print(r[['j7','j2024']].median(),r.query("q<.05")[['low','high','nb_class','j7','j2024']].round(4))
print('curvature',r[r.q_curve<.05].index,'n50',r.q_n50.count(),(r.q_n50<.05).sum(),'ml',d[m].topic.value_counts().to_dict())

checks=[]
for topic,term in [(1,'survey'),(25,'supracondylar')]:
 texts=s[d.topic==topic]
 checks.append(dict(topic=topic,term=term,hits=texts.str.contains(term,case=False).sum(),n=len(texts)))
pd.DataFrame(checks).to_csv(R/'label_checks.csv',index=False)
