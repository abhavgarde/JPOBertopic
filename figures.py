from collect import R, P
import textwrap
import pandas as pd, numpy as np, matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.backends.backend_pdf import PdfPages
from scipy.cluster.hierarchy import linkage, dendrogram
from scipy.spatial.distance import squareform
import pymupdf as fitz

plt.rcParams.update(
    {
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#B9C6CC",
        "axes.labelcolor": "#193849",
        "text.color": "#15354C",
        "axes.titlecolor": "#15354C",
        "font.family": "DejaVu Sans",
        "pdf.fonttype": 42,
    }
)
palette = {
    "Emerging": "#008574",
    "Hot": "#C07100",
    "Stable": "#4974A1",
    "Cold": "#AE4653",
}
r = (
    pd.read_csv(R / "trends.csv")
    .merge(pd.read_csv("labels.csv"), on="topic", validate="one_to_one")
    .set_index("topic")
)
c = pd.read_csv(R / "counts.csv", index_col=0)
c.columns = c.columns.astype(int)
assert len(r) == len(c.columns[c.columns >= 0])
s = c.div(c.sum(axis=1), axis=0) * 100
years = c.index.to_numpy()
labels = {i: f"{i:02d}   {row.label}" for i, row in r.iterrows()}
colors = r["class"].map(palette)


def new(title, subtitle, w=11, h=7):
    fig, ax = plt.subplots(figsize=(w, h))
    fig.text(0.04, 1 - 0.37 / h, title, fontsize=17, weight="bold")
    fig.text(0.04, 1 - 0.66 / h, subtitle, fontsize=10, color="#425C6A")
    return fig, ax


def save(fig, key):
    h = fig.get_figheight()
    fig.tight_layout(rect=(0.025, 0.25 / h, 0.98, 1 - 0.85 / h))
    fig.text(
        0.04,
        0.15 / h,
        "JPO     /     2006–2025                                      Exploratory analysis     •     Regular issues only",
        fontsize=8,
        color="#526976",
    )
    fig.savefig(R / (key + ".pdf"))
    fig.savefig(R / (key + ".png"), dpi=400 if key=="06_domains" else 160)
    plt.close(fig)


def legend(ax):
    ax.legend(
        handles=[
            Patch(color=v, label=k) for k, v in palette.items() if k in set(r["class"])
        ],
        ncol=4,
        frameon=False,
        loc="lower left",
        bbox_to_anchor=(0, 1),
        fontsize=9,
    )


def ticks(ax):
    ax.set_xticks([2006, 2010, 2015, 2020, 2025])
    ax.grid(axis="y", alpha=0.18)


fig, ax = new(
    "Annual volume of eligible publications",
    "English-language JPO articles with eligible abstracts by issue year",
)
ax.bar(years, c.sum(axis=1), color="#147979")
ticks(ax)
ax.set_ylabel("Publications")
save(fig, "00_volume")
fig, axs = plt.subplots(5, 2, figsize=(12, 12))
fig.text(0.04, 0.97, "Annual share of the ten largest topics", size=18, weight="bold")
fig.text(
    0.04,
    0.946,
    "Percentage of all eligible publications each year, including unclustered records in the denominator",
)
top = r.nlargest(10, "n").index
for ax, i in zip(axs.flat, top):
    ax.plot(
        years,
        s[i],
        color=colors[i],
        lw=2,
        ls="--" if r.loc[i, "class"] == "Cold" else "-",
    )
    ax.set_title(
        textwrap.fill(labels[i] + "   /   " + r.loc[i, "class"],53), loc="left", size=8.6, weight="bold"
    )
    ax.set_ylim(0, s[top].max().max() * 1.08)
    ticks(ax)
save(fig, "02_largest")
for kind in ["03_size", "04_slopes", "05_periods"]:
    order = (
        r.sort_values("n", ascending=False).index
        if kind == "03_size"
        else r.sort_values("slope", ascending=False).index
    )
    a = r.loc[order]
    y = np.arange(len(a))
    title, sub = {
        "03_size": (
            "Publications per topic",
            "Total assigned documents across 20 years. Unmatched publications are excluded here.",
        ),
        "04_slopes": (
            "Annual change in publication share",
            "OLS slope in percentage points per year with 95% confidence intervals. Color uses FDR-adjusted tests.",
        ),
        "05_periods": (
            "When each topic was published",
            "Each row sums to 100% before rounding. Darker cells indicate a larger share of that topic’s publications.",
        ),
    }[kind]
    fig, ax = new(title, sub, 13.5, 2.3 + 0.235 * len(r))
    if kind == "03_size":
        bars = ax.barh(y, a.n, color=colors[order])
        ax.bar_label(bars, padding=3, size=8)
        ax.set_xlim(0, a.n.max() * 1.13)
    elif kind == "04_slopes":
        ax.axvline(0, color="#899da8", lw=1)
        ax.hlines(y, a.low, a.high, color=colors[order], lw=1.6)
        ax.scatter(a.slope, y, c=colors[order], s=22)
    else:
        data = np.array(
            [c.loc[j : j + 3, order].sum() / a.n * 100 for j in range(2006, 2026, 4)]
        ).T
        ax.imshow(data, cmap="Blues", aspect="auto", vmin=0, vmax=80)
        for (i, j), v in np.ndenumerate(data):
            ax.text(
                j,
                i,
                f"{v:.0f}%",
                ha="center",
                va="center",
                color="white" if v > 45 else "#142D40",
                size=8,
            )
        ax.set_xticks(range(5), [f"{j}–{j+3}" for j in range(2006, 2026, 4)])
    ax.set_yticks(y, [labels[i] for i in order], fontsize=9)
    for t, i in zip(ax.get_yticklabels(), order):
        t.set_color(colors[i])
    ax.set_ylim(len(a) - 0.5, -0.5)
    legend(ax)
    save(fig, kind)
g = c[r.index].T.groupby(r.domain).sum().T
g = g.div(g.sum(axis=1), axis=0) * 100
g.to_csv(R / "domains.csv")
fig, ax = new(
    "Clinical domains across 20 years",
    "Share of clustered publications only. Each topic contributes to one clinical domain.",
    12,
)
ax.stackplot(
    years,
    g.T.to_numpy(),
    labels=g.columns,
    colors=plt.cm.tab20(np.linspace(0, 1, 20))[::2].tolist() + ["#644C81", "#EFAC76", "#23495F"],
)
ax.set(xlim=(2006, 2025), ylim=(0, 100), ylabel="Clustered publications (%)")
ticks(ax)
ax.legend(loc="center left", bbox_to_anchor=(1, 0.5), frameon=False, reverse=True)
save(fig, "06_domains")
fig, ax = new(
    "Unmatched publications",
    "Annual share without a clinical group, including nine additional unmatched records",
)
noise = s.get(-1, pd.Series(0, index=years))
ax.plot(years, noise, "o-", color="#196A77")
ax.plot(years, np.polyval(np.polyfit(years, noise, 1), years), "--", color="#BA5540")
ax.set_ylim(bottom=0)
ticks(ax)
ax.set_ylabel("Unmatched (%)")
save(fig, "S1_noise")
fig, ax = new(
    "Agreement between trend models",
    "Each point represents one topic. Labels identify topics with different classifications across models.",
)
ax.axvline(0, c="#BAC6CB")
ax.axhline(0, c="#BAC6CB")
ax.scatter(r.slope, r.log_rate, c=colors)
for i in r.index[r["class"] != r.nb_class]:
    ax.annotate(
        str(i), (r.slope[i], r.log_rate[i]), xytext=(4, 3), textcoords="offset points"
    )
ax.set(
    xlabel="OLS slope (percentage points per year)",
    ylabel="Negative binomial log rate ratio per year",
)
legend(ax)
save(fig, "S2_agreement")
similarity = np.load(P / "similarity.npy")
distance = np.clip(1 - similarity, 0, 1)
fig, ax = new(
    "Topic hierarchy",
    "Average linkage on cosine distance between topic term profiles",
    13.5,
    2 + 0.24 * len(r),
)
dendrogram(
    linkage(squareform(distance, checks=False), method="average"),
    orientation="right",
    labels=[labels[i] for i in r.index],
    leaf_font_size=9,
    ax=ax,
    color_threshold=0,
    above_threshold_color="#286977",
)
save(fig, "S4_hierarchy")
from sklearn.manifold import MDS

xy = MDS(n_components=2, metric="precomputed", random_state=42, n_init=4).fit_transform(
    distance
)
fig, ax = new(
    "Topic map",
    "Relative positions summarize distances between term profiles. Circle area reflects topic size.",
)
ax.scatter(*xy.T, s=r.n * 4, c=colors, alpha=0.55)
for i, (x, y) in enumerate(xy):
    ax.text(x, y, str(r.index[i]), ha="center", va="center", size=8)
ax.axis("off")
legend(ax)
save(fig, "S5_map")
terms = pd.read_csv(R / "terms.csv", keep_default_na=False)
fig, axs = plt.subplots(5, 2, figsize=(12, 15))
fig.text(
    0.04, 0.97, "Highest-weight terms in the ten largest topics", size=17, weight="bold"
)
fig.text(0.04, 0.948, "Class-based TF–IDF weights, displayed within each topic")
for ax, i in zip(axs.flat, top):
    z = terms[terms.topic == i].head(6).iloc[::-1]
    ax.barh(z.term, z.weight, color=colors[i])
    ax.set_title(textwrap.fill(labels[i],52), loc="left", size=8.6, weight="bold")
save(fig, "S6_terms")
book = fitz.open()
for path in sorted(R.glob("*.pdf")):
    if path.name == "atlas.pdf":
        continue
    with fitz.open(path) as page:
        book.insert_pdf(page)
book.save(R / "atlas.pdf")
