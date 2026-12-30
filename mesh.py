"""MeSH descriptor co-occurrences for a conventional bibliometric comparator."""
from collect import P, R, ET
from collections import Counter
from itertools import combinations
import pandas as pd, networkx as nx, matplotlib.pyplot as plt

a = pd.read_csv(R / "screen.csv").query("reason=='included'")
eligible = set(a.pmid)
by_id = {}
for f in P.glob("*.xml"):
    for m in ET.parse(f).findall("./PubmedArticle/MedlineCitation"):
        i = int(m.findtext("PMID"))
        if i in eligible:
            by_id[i] = sorted(
                {
                    v.text
                    for v in m.findall("MeshHeadingList/MeshHeading/DescriptorName")
                }
            )
assert set(by_id) == eligible
a["indexed"] = a.pmid.map(lambda i: bool(by_id[i]))
a.groupby("year").indexed.agg(["sum", "size", "mean"]).to_csv(R / "mesh_coverage.csv")
skip = set(
    "Humans|Male|Female|Adult|Young Adult|Middle Aged|Adolescent|Child|Aged|Animals|Retrospective Studies|Follow-Up Studies|Treatment Outcome|Prospective Studies|Time Factors|Risk Factors|United States|Case-Control Studies|Cohort Studies|Age Factors|Sex Factors|Surveys and Questionnaires|Reproducibility of Results|Athletic Injuries|Athletes|Sports|Child, Preschool|Aged, 80 and over".split(
        "|"
    )
)
freq = Counter(w for terms in by_id.values() for w in terms if w not in skip)
keys = sorted(freq, key=lambda w: (-freq[w], w))[:60]
co = Counter(
    pair
    for terms in by_id.values()
    for pair in combinations(sorted(set(terms) & set(keys)), 2)
)
edges = pd.DataFrame(
    [(u, v, n, n / (freq[u] * freq[v]) ** 0.5) for (u, v), n in sorted(co.items())],
    columns=["source", "target", "count", "cosine"],
)
edges.to_csv(R / "mesh_edges.csv", index=False)
g = nx.Graph()
g.add_nodes_from(keys)
for u in keys:
    for e in (
        edges[(edges.source == u) | (edges.target == u)]
        .nlargest(3, "cosine")
        .itertuples()
    ):
        g.add_edge(e.source, e.target, weight=e.cosine)
groups = nx.community.louvain_communities(g, seed=42)
group = {w: i for i, ws in enumerate(groups) for w in ws}
pd.DataFrame(
    [(w, freq[w], group[w]) for w in keys],
    columns=["descriptor", "documents", "community"],
).to_csv(R / "mesh_nodes.csv", index=False)
with open(R / "mesh.net", "w") as f:
    print("*Vertices", len(keys), file=f)
    for i, w in enumerate(keys, 1):
        print(i, '"' + w + '"', file=f)
    print("*Edges", file=f)
    for e in edges.itertuples():
        print(keys.index(e.source) + 1, keys.index(e.target) + 1, e.count, file=f)
fig, ax = plt.subplots(figsize=(12, 11))
pos = nx.spring_layout(g, seed=42, iterations=300, weight="weight")
nx.draw_networkx_edges(
    g, pos, alpha=0.23, ax=ax, width=[g[u][v]["weight"] * 6 for u, v in g.edges]
)
nx.draw_networkx_nodes(
    g,
    pos,
    node_size=[freq[u] * 1.8 for u in g],
    node_color=[group[u] for u in g],
    cmap="tab10",
    alpha=0.74,
    ax=ax,
)
nx.draw_networkx_labels(
    g,
    pos,
    labels={u: u for u in keys[:18]},
    font_size=8,
    ax=ax,
    bbox=dict(fc="white", alpha=0.8, ec="none", pad=1),
)
ax.set_title(
    "JPO   /   MeSH co-occurrence among indexed publications, 2006–2025\n60 descriptors, three strongest cosine links per term, 18 most frequent labeled",
    loc="left",
)
ax.axis("off")
fig.savefig(R / "S3_mesh.pdf", bbox_inches="tight")
