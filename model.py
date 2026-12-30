"""Prespecified primary fit and robustness checks."""
from collect import P, R
import numpy as np, pandas as pd, random, json
from umap import UMAP
from hdbscan import HDBSCAN
from bertopic import BERTopic
from sklearn.feature_extraction.text import CountVectorizer, ENGLISH_STOP_WORDS
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.metrics.pairwise import cosine_similarity
import sys

stop = sorted(
    set(ENGLISH_STOP_WORDS)
    | set(
        "study studies patient patients group groups results conclusion purpose methods background significantly significant compared greater higher lower analysis clinical outcomes outcome mean months years year follow time level evidence data differences difference respectively included total authors using used design cohort retrospective prospective risk evaluated performed sports medicine treatment injury injuries surgery surgical associated showed reported rate rates test based postoperative preoperative return sport type cases scores score average number range confidence interval ci vs mm kg age male female right left days weeks controls control value values measured effect different determine assessed evaluate present followup new factors high low analysis systematic review meta randomized controlled trial literature research".split()
    )
)


def make(seed=42, neighbors=10, size=20):
    return BERTopic(
        umap_model=UMAP(
            n_neighbors=neighbors,
            n_components=5,
            min_dist=0,
            metric="cosine",
            random_state=seed,
            n_jobs=1,
        ),
        hdbscan_model=HDBSCAN(
            min_cluster_size=size,
            min_samples=5,
            cluster_selection_method="eom",
            prediction_data=True,
        ),
        vectorizer_model=CountVectorizer(
            stop_words=stop,
            token_pattern=r"(?u)\b[a-z][a-z]+\b",
            ngram_range=(1, 2),
            min_df=1,
        ),
        top_n_words=10,
        verbose=True,
    )


def run():
    import combine

    np.random.seed(42)
    random.seed(42)
    df = pd.read_json(P / "corpus.jsonl", lines=True)
    x = np.load(P / "complete.npy")
    docs = (df.title + ". " + df.abstract).tolist()
    assert len(x) == len(docs)
    model = make()
    t, prob = model.fit_transform(docs, embeddings=x)
    df["topic"] = t
    df["membership"] = prob
    df[["pmid", "year", "topic", "membership"]].to_csv(
        R / "assignments.csv", index=False
    )
    z = model.umap_model.embedding_
    np.save(P / "projection.npy", z)
    names = []
    terms = []
    reps = []
    centers = []
    for topic, g in df[df.topic >= 0].groupby("topic"):
        words = model.get_topic(topic)
        names.append(
            dict(topic=topic, n=len(g), keywords=" | ".join(w for w, v in words))
        )
        terms.extend(dict(topic=topic, term=w, weight=v) for w, v in words)
        center = x[g.index].mean(0)
        centers.append(center)
        for i in g.index[np.argsort(-(x[g.index] @ center))[:15]]:
            reps.append(
                dict(
                    topic=topic,
                    pmid=df.pmid[i],
                    year=df.year[i],
                    url="https://pubmed.ncbi.nlm.nih.gov/" + str(df.pmid[i]) + "/",
                )
            )
    pd.DataFrame(names).to_csv(R / "keywords.csv", index=False)
    pd.DataFrame(terms).to_csv(R / "terms.csv", index=False)
    pd.DataFrame(reps).to_csv(R / "representatives.csv", index=False)
    np.save(P / "centers.npy", centers)
    np.save(P / "similarity.npy", cosine_similarity(model.c_tf_idf_[-len(names) :]))
    print("topics", len(names), "noise", t.count(-1), flush=True)


def robustness():
    x = np.load(P / "complete.npy")
    base = pd.read_csv(R / "assignments.csv")
    out = []
    saved = {}
    assignments = base[["pmid","year"]].copy()
    for seed, k, size in [
        (42, 10, 20),
        (7, 10, 20),
        (2024, 10, 20),
        (42, 15, 20),
        (42, 10, 30),
        (42, 15, 30),
        (7, 15, 30),
        (2024, 15, 30),
        (7,10,30), (2024,10,30),
    ]:
        m = make(seed, k, size)
        if (seed, k, size) == (42, 10, 20):
            z = np.load(P / "projection.npy")
            t = base.topic.to_numpy()
        else:
            if (seed,k) not in saved: saved[seed,k] = m.umap_model.fit_transform(x)
            z = saved[seed,k]
            t = m.hdbscan_model.fit_predict(z)
        saved[seed,k]=z
        assignments[f"s{seed}_k{k}_m{size}"]=t
        assignments.to_csv(R/"sensitivity_assignments.csv", index=False)
        keep = t >= 0
        out.append(
            dict(
                seed=seed,
                neighbors=k,
                min_size=size,
                topics=len(set(t[keep])),
                noise=1 - keep.mean(),
                ARI_all=adjusted_rand_score(base.topic, t),
                silhouette_5d=silhouette_score(
                    z[keep], t[keep], sample_size=min(5000, keep.sum()), random_state=42
                ),
            )
        )
        pd.DataFrame(out).to_csv(R / "sensitivity.csv", index=False)


if __name__ == "__main__":
    robustness() if "sensitivity" in sys.argv else run()
