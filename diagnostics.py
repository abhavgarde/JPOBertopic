"""Summarize topic coherence and stability using complete abstracts as documents."""
from collect import P, R
import pandas as pd, numpy as np
from itertools import combinations
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import adjusted_rand_score
from model import stop

docs = pd.read_json(P / "corpus.jsonl", lines=True)
for prefix in ("raw_", ""):
    terms = pd.read_csv(R / (prefix+"terms.csv"), keep_default_na=False)
    words = sorted(set(terms.term))
    x = CountVectorizer(
        stop_words=stop,
        token_pattern=r"(?u)\b[a-z][a-z]+\b",
        binary=True,
        vocabulary=words,
        ngram_range=(1, 2),
    ).fit_transform(docs.title + ". " + docs.abstract)
    joint = (x.T @ x).toarray() / len(docs)
    freq = joint.diagonal()
    rows = []
    for i, g in terms.groupby("topic"):
        vals = []
        for a, b in combinations([words.index(w) for w in g.term], 2):
            p = joint[a, b]
            vals.append(np.log(p / (freq[a] * freq[b])) / -np.log(p) if p > 0 else -1)
        rows.append(dict(topic=i, document_npmi=np.mean(vals)))
    pd.DataFrame(rows).to_csv(R / (prefix+"coherence.csv"), index=False)
    w = pd.read_csv(R / (prefix+"window_check.csv"))
    print("Mean document NPMI", np.mean([row["document_npmi"] for row in rows]))
    print("Diversity", len(words) / len(terms))
    print("ARI", adjusted_rand_score(w.topic, w.first_window_topic))
