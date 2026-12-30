import re, json, csv, numpy as np
from pathlib import Path
from sklearn.metrics import silhouette_score
from gensim.models import CoherenceModel
from gensim.corpora import Dictionary
p=Path('.')
docs=[json.loads(l) for l in open(p/'private/corpus.jsonl')]
a=list(csv.DictReader(open(p/'results/assignments.csv')))
assert all(str(d['pmid'])==r['pmid'] for d,r in zip(docs,a,strict=True))
y=np.array([int(row['topic']) for row in a])
x=np.load(p/'private/complete.npy')
idx=np.flatnonzero(y!=-1)
np.random.seed(42)
s=idx
print('sil',silhouette_score(x[s],y[s],metric='cosine'),silhouette_score(x[idx],y[idx],metric='cosine'),flush=True)
words=[r['keywords'].split(' | ') for r in csv.DictReader(open(p/'results/keywords.csv'))]
t=re.compile(r"[a-z0-9]+(?:[-'][a-z0-9]+)*")
texts=[t.findall((d['title']+'. '+d['abstract']).lower()) for d in docs]
dictionary=Dictionary(texts)
print('div',len(set(sum(words,[])))/len(sum(words,[])),'matched',sum(w in dictionary.token2id for w in sum(words,[])),flush=True)
m=CoherenceModel(topics=words,texts=texts,dictionary=dictionary,coherence='c_npmi',processes=1)
out=dict(window=m.window_size,c_npmi=m.get_coherence(),cosine_silhouette=float(silhouette_score(x[idx],y[idx],metric='cosine')),matched=sum(w in dictionary.token2id for w in sum(words,[])),total=len(sum(words,[])))
print(out)
(p/'results/secondary_metrics.json').write_text(json.dumps(out,indent=2))
