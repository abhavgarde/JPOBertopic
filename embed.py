import torch, numpy as np, pandas as pd, time, hashlib
from transformers import AutoTokenizer, AutoModel
from collect import P, R

torch.set_num_threads(6)
torch.manual_seed(42)
device = (
    "cuda"
    if torch.cuda.is_available()
    else "mps"
    if torch.backends.mps.is_available()
    else "cpu"
)
print(device, flush=True)
model = AutoModel.from_pretrained(P / "bert").eval().to(device)
tok = AutoTokenizer.from_pretrained(P / "bert")
df = pd.read_json(P / "corpus.jsonl", lines=True)
docs = (df.title + ". " + df.abstract).tolist()
lengths = np.array([len(x) for x in tok(docs, verbose=False)["input_ids"]])
pd.DataFrame(dict(pmid=df.pmid, tokens=lengths)).to_csv(R / "tokens.csv", index=False)
order = np.argsort(lengths, kind="stable")
vectors = np.empty((len(df), 768), dtype="float32")
start = time.time()
with torch.inference_mode():
    for j in range(0, len(df), 16):
        idx = order[j : j + 16]
        texts = [docs[i] for i in idx]
        f = P / (hashlib.sha256("\n".join(texts).encode()).hexdigest() + ".npy")
        if not f.exists():
            x = tok(
                texts,
                return_tensors="pt",
                padding=True,
                truncation=True,
                max_length=512,
            ).to(device)
            h = model(**x).last_hidden_state
            v = torch.nn.functional.normalize(
                (h * x.attention_mask.unsqueeze(-1)).sum(1), dim=1
            )
            np.save(f, v.cpu().numpy())
        vectors[idx] = np.load(f)
        if j % 160 == 0:
            print(j, lengths[idx[-1]], round(time.time() - start, 1), flush=True)
assert np.isfinite(vectors).all()
np.save(P / "vectors.npy", vectors)
