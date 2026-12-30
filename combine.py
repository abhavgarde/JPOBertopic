from collect import P, R
import numpy as np, pandas as pd

lengths = pd.read_csv(R / "tokens.csv").tokens.to_numpy() - 2
tail = np.load(P / "tails.npy")
assert np.array_equal(np.linalg.norm(tail, axis=1) > 0, lengths > 510)
x = (
    np.load(P / "vectors.npy") * np.minimum(lengths, 510)[:, None]
    + tail * np.maximum(lengths - 510, 0)[:, None]
)
x = (x / np.linalg.norm(x, axis=1, keepdims=True)).astype("float32")
np.save(P / "complete.npy", x)
df = (
    pd.read_csv(R / "screen.csv")
    .query("reason=='included'")
    .merge(pd.read_csv(R / "tokens.csv"))
)
df.assign(over_limit=df.tokens > 512).groupby("year").over_limit.agg(
    ["sum", "size", "mean"]
).to_csv(R / "length_by_year.csv")
