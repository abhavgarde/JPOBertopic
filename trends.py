from collect import R
import pandas as pd, numpy as np, statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

d = pd.read_csv(R / "assignments.csv")
years = np.arange(2006, 2026)
counts = pd.crosstab(d.year, d.topic).reindex(years, fill_value=0)
n = counts.sum(axis=1).values
share = counts.div(n, axis=0) * 100
assert np.array_equal(n, pd.read_csv(R / "annual.csv").eligible)
counts.to_csv(R / "counts.csv")
share.to_csv(R / "shares.csv")
x = years - years.mean()
X = sm.add_constant(x)
rows = []
for t in counts.columns:
    if t < 0:
        continue
    y = counts[t].values
    s = share[t].values
    fit = sm.OLS(s, X).fit()
    curve = sm.OLS(s, np.column_stack([X, x * x])).fit()
    mu = sm.GLM(y, X, family=sm.families.Poisson(), offset=np.log(n)).fit().fittedvalues
    alpha = max(1e-8, np.sum((y - mu) ** 2 - y) / np.sum(mu**2))
    nb = sm.GLM(
        y, X, offset=np.log(n), family=sm.families.NegativeBinomial(alpha=alpha)
    ).fit()
    rows.append(
        dict(
            topic=t,
            recent=y[-10:].sum() / y.sum(),
            slope=fit.params[1],
            low=fit.conf_int()[1, 0],
            high=fit.conf_int()[1, 1],
            p=fit.pvalues[1],
            p_curve=curve.pvalues[2],
            dispersion=alpha,
            log_rate=nb.params[1],
            p_nb=nb.pvalues[1],
        )
    )
r = pd.DataFrame(rows)
for suffix in ["", "_nb", "_curve"]:
    r["q" + suffix] = multipletests(r["p" + suffix], method="fdr_bh")[1]


def classify(b, q, recent):
    if q >= 0.05:
        return "Stable"
    if b < 0:
        return "Cold"
    return "Emerging" if recent >= 0.60 else "Hot"


r["class"] = [classify(a, b, c) for a, b, c in zip(r.slope, r.q, r.recent)]
r["nb_class"] = [classify(a, b, c) for a, b, c in zip(r.log_rate, r.q_nb, r.recent)]
r = r.merge(pd.read_csv(R / "keywords.csv"), on="topic", validate="one_to_one")
big = r.n >= 50
r.loc[big, "q_n50"] = multipletests(r.loc[big, "p"], method="fdr_bh")[1]
r.to_csv(R / "trends.csv", index=False)
for k in ["Emerging", "Hot", "Cold", "Stable"]:
    r[r["class"] == k].sort_values("slope", ascending=k == "Cold").to_csv(
        R / (k.lower() + ".csv"), index=False
    )
print(r["class"].value_counts(), (r["class"] == r.nb_class).mean())
