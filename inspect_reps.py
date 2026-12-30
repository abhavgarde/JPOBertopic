import pandas as pd,numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
d=pd.read_csv('results/representatives.csv').merge(pd.read_json('private/corpus.jsonl',lines=True)[['pmid','title','abstract']],on='pmid')
v=TfidfVectorizer(stop_words='english',token_pattern=r'(?u)\b[a-z][a-z]+\b',min_df=2,sublinear_tf=True)
x=v.fit_transform(d.title+' '+d.abstract)
t=v.get_feature_names_out()
for i,g in d.groupby('topic'):
 y=x[g.index].toarray()
 print(i, ' '.join(t[(-y.mean(0)).argsort()[:6]]),'|',g.title.iloc[0][:77], '|',g.title.iloc[1][:55])
