exec(open('inspect_reps.py').read().split('for i,g in d.groupby')[0])
import json,html
from pathlib import Path
h=html.escape
r=json.load(open('manuscript/topics.json'))
f=open('results/topic_review.html','w')
print('''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>JPO topic review</title><style>body{max-width:1000px;margin:40px auto;padding:0 20px;color:#17364a;font:16px/1.55 system-ui}details{border-top:1px solid #bac6cc;padding:12px 0}summary{cursor:pointer;font-weight:600}a{color:#00675c}small{color:#436275}li{margin:8px 0}button{margin:12px 8px 20px 0;padding:7px 14px}</style><h1>JPO topic review, 2006–2025</h1><p>38 labels · 570 representative records</p><p>Within each topic, the 15 articles closest to the mean embedding are ordered by cosine similarity. Topic IDs retain their original numbering. Group 31 was dissolved after review. The ten topic terms come from BERTopic. The accompanying five terms per article are drawn from its title and abstract by TF–IDF across the 570 records. They are cues for reviewing the PubMed article, not a clinical relevance score. Separate lists show reassigned articles outside the central sample. The sample emphasizes central publications and cannot establish how well a label describes every article.</p><button onclick="document.querySelectorAll('details').forEach(x=>x.open=true)">Expand all</button><button onclick="document.querySelectorAll('details').forEach(x=>x.open=false)">Collapse all</button>''',file=f)
titles=pd.read_json('private/corpus.jsonl',lines=True).set_index('pmid').title
for a in sorted(r,key=lambda a:a['topic']):
 i=a['topic'];g=d[d.topic==i]
 print(f'<details><summary>{i:02d}　{h(a["label"])}　 ·　{a["n"]} articles</summary><p>{h(a["keywords"])}</p><ol>',file=f)
 for j,b in g.iterrows():
  terms=', '.join(t[(-x[j].toarray()[0]).argsort()[:5]])
  print(f'<li><a target="_blank" rel="noopener" href="https://pubmed.ncbi.nlm.nih.gov/{b.pmid}/">{b.pmid}</a>　{h(b.title)}<br><small>{h(terms)}</small></li>',file=f)
 print('</ol>',file=f)
 moves=pd.read_csv('data/clinical_moves.csv')
 extra=moves[(moves.to_topic==i)&~moves.pmid.isin(g.pmid)]
 if len(extra):
  print('<p><b>Additional articles reassigned after review</b></p><ul>',file=f)
  for pmid in extra.pmid:
   title=titles.at[pmid]
   print(f'<li><a target="_blank" rel="noopener" href="https://pubmed.ncbi.nlm.nih.gov/{pmid}/">{pmid}</a>　{h(title)}</li>',file=f)
  print('</ul>',file=f)
 print('</details>',file=f)
f.close()
