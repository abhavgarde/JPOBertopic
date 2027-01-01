from collect import R, json
import pandas as pd, numpy as np

d = pd.read_csv(R / "screen.csv")
q = json.loads((R / "search.json").read_text())
assert set(d.pmid) == {int(i) for block in q for i in block["idlist"]}
assert d.pmid.is_unique and len(d) == 4556
c = d.query("reason=='included'")
assert set(c[c.doi.notna() & c.doi.duplicated(False)].pmid)=={17195800,17195806} and len(c)==3902
assert c.words.min() >= 50
assert len(c)==pd.read_csv(R/"annual.csv").eligible.sum()
a = pd.read_csv(R / "assignments.csv")
assert a[["pmid", "year"]].equals(c[["pmid", "year"]].reset_index(drop=True))
s = pd.read_csv(R / "shares.csv", index_col=0)
assert np.allclose(s.sum(axis=1), 100) and list(s.index) == list(range(2006, 2026))
t = pd.read_csv(R / "trends.csv")
assert t.n.sum() + a.topic.eq(-1).sum() == len(c)
assert t.q.between(0, 1).all() and t.q_nb.between(0, 1).all()
assert np.allclose(t.slope, [np.polyfit(s.index, s[str(i)], 1)[0] for i in t.topic])
assert len(pd.read_csv(R / "representatives.csv")) == t.n.clip(upper=15).sum()
print(
    "Verified screening, year denominators, topic assignments, slopes and adjusted tests."
)
dates=pd.read_csv(R/'date_audit.csv')
assert len(dates)==243 and dates.match.all() and dates.reason.eq('included').sum()==202
assert dates.pmid.is_unique and set(dates.pmid)<=set(d.pmid)
assert c.abstract_flag.sum()==0
# Flags in the screening ledger include matches with subsequently excluded records.
docs=pd.read_json('private/corpus.jsonl',lines=True)
key=docs.title.str.lower().str.replace(r'\W+','',regex=True)
assert set(docs.loc[key.duplicated(False),'pmid'])=={28430703,30074590}
print('Verified publisher dates and duplicate audit among included articles.')
assert not c.supplement.any() and d.supplement.sum()==233 and d.reason.eq('supplement').sum()==193
assert len(t)==38 and t.n.sum()==2565 and 31 not in t.topic.values
moves=pd.read_csv('data/clinical_moves.csv').set_index('pmid')
assert set(a.loc[a.topic!=a.pre_review_topic,'pmid'])==set(moves.index)
assert a.set_index('pmid').loc[moves.index,'topic'].equals(moves.to_topic)
assert (a.pre_review_topic.eq(0)==a.raw_topic.isin([0,9])).all() and a.pre_review_topic.eq(0).sum()==338
assert a.topic.eq(-1).sum()==1337 and a.raw_topic.eq(-1).sum()==1328
assert len(pd.read_csv(R/'sensitivity.csv'))==10
assert set(pd.read_csv(R/'representatives.csv').pmid)<=set(c.pmid)
print('Verified supplement exclusions, clinical consolidation and reported classes.')
