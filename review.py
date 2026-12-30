"""Generate a blank independent-review template without changing adjudications."""
from collect import R
import pandas as pd

rep = pd.read_csv(R / "representatives.csv")
rep["rank"] = rep.groupby("topic").cumcount() + 1
wide = rep.pivot(index="topic", columns="rank", values="url").add_prefix("article_")
r = pd.read_csv(R / "keywords.csv").merge(wide, on="topic")
for col in ["independent_label", "clinical_domain", "confidence", "comments"]:
    r[col] = ""
r.to_csv(R / "review_template.csv", index=False)
