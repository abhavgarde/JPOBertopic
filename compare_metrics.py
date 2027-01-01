"""Run under the separate Gensim environment after diagnostics.py."""
import re,json,csv,numpy as np
from pathlib import Path
from sklearn.metrics import silhouette_samples
from gensim.models import CoherenceModel
from gensim.corpora import Dictionary
R=Path('results')
docs=[json.loads(l) for l in open('private/corpus.jsonl')]
x=np.load('private/complete.npy')
z=np.load('private/projection.npy')
t=re.compile(r"[a-z0-9]+(?:[-'][a-z0-9]+)*")
texts=[t.findall((d['title']+'. '+d['abstract']).lower()) for d in docs]
dictionary=Dictionary(texts)
rows=[]
for prefix,role in [('raw_','Primary'),('','Clinical review')]:
 a=list(csv.DictReader(open(R/(prefix+'assignments.csv'))))
 assert all(str(d['pmid'])==r['pmid'] for d,r in zip(docs,a,strict=True))
 y=np.array([int(row['topic']) for row in a])
 idx=np.flatnonzero(y!=-1)
 if prefix: fracture=np.isin(y[idx],[0,9])
 else: fracture=np.array([int(a[i]["pre_review_topic"])==0 for i in idx])
 words=[r['keywords'].split(' | ') for r in csv.DictReader(open(R/(prefix+'keywords.csv')))]
 m=CoherenceModel(topics=words,texts=texts,dictionary=dictionary,coherence='c_npmi',window_size=10,processes=1)
 v=silhouette_samples(x[idx],y[idx],metric='cosine')
 w=silhouette_samples(z[idx],y[idx],metric='euclidean')
 out=dict(window=m.window_size,c_npmi=m.get_coherence(),cosine_silhouette=float(v.mean()),matched=sum(w in dictionary.token2id for w in sum(words,[])),total=len(sum(words,[])))
 (R/(prefix+'secondary_metrics.json')).write_text(json.dumps(out,indent=2))
 doc=np.mean([float(i['document_npmi']) for i in csv.DictReader(open(R/(prefix+'coherence.csv')))])
 row=dict(role=role,topics=len(words),assigned=len(idx),unassigned=len(y)-len(idx),document_npmi=doc,**out,unique=len(set(sum(words,[]))),diversity=len(set(sum(words,[])))/out['total'],silhouette_5d=w.mean(),fracture_5d=w[fracture].mean(),other_5d=w[~fracture].mean(),fracture_cosine=v[fracture].mean(),other_cosine=v[~fracture].mean())
 print(row,flush=True);rows.append(row)
with open(R/'validation_comparison.csv','w',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');writer.writeheader();writer.writerows(rows)
