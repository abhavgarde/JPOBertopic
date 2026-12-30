"""Sensitivity to the 512-token cap. Pool separate trailing windows by token count."""
from collect import P, R
import torch, numpy as np, pandas as pd, sys

if "encode" in sys.argv:
    from transformers import AutoTokenizer, AutoModel

    torch.set_num_threads(3)
    model = AutoModel.from_pretrained(P / "bert").eval()
    tok = AutoTokenizer.from_pretrained(P / "bert")
    df = pd.read_json(P / "corpus.jsonl", lines=True)
    tokens = tok(
        (df.title + ". " + df.abstract).tolist(),
        add_special_tokens=False,
        verbose=False,
    )["input_ids"]
    tail = np.zeros((len(df), 768), dtype="float32")
    order = sorted(
        [i for i, s in enumerate(tokens) if len(s) > 510], key=lambda i: len(tokens[i])
    )
    assert max(map(len, tokens)) <= 1020
    with torch.inference_mode():
        for j in range(0, len(order), 32):
            idx = order[j : j + 32]
            batch = [
                dict(input_ids=tok.build_inputs_with_special_tokens(tokens[i][510:]))
                for i in idx
            ]
            data = tok.pad(batch, padding=True, return_tensors="pt")
            h = model(**data).last_hidden_state
            tail[idx] = torch.nn.functional.normalize(
                (h * data.attention_mask.unsqueeze(-1)).sum(1), dim=1
            ).numpy()
    np.save(P / "tails.npy", tail)
else:
    from model import make, adjusted_rand_score

    x = np.load(P / "vectors.npy")
    m = make()
    t = m.hdbscan_model.fit_predict(m.umap_model.fit_transform(x))
    df = pd.read_csv(R / "assignments.csv")
    df["first_window_topic"] = t
    df.to_csv(R / "window_check.csv", index=False)
    print(
        "ARI",
        adjusted_rand_score(df.topic, t),
        "clusters",
        len(set(t[t >= 0])),
        "noise",
        np.mean(t == -1),
    )
