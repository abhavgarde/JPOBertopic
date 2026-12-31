from collect import P, R, ET, json, hashlib
import re, pandas as pd


def value(el):
    return " ".join("".join(el.itertext()).split()) if el is not None else ""


excluded = {
    "Editorial",
    "Letter",
    "Comment",
    "Published Erratum",
    "Retracted Publication",
    "News",
    "Biography",
    "Personal Narrative",
    "Retraction of Publication",
}
ids = [i for q in json.loads((R / "search.json").read_text()) for i in q["idlist"]]
rows = []
for file in sorted(P.glob("*.xml")):
    for article in ET.parse(file).findall("./PubmedArticle"):
        m = article.find("MedlineCitation")
        pmid = m.findtext("PMID")
        if pmid not in ids:
            continue
        a = m.find("Article")
        journal = m.findtext("MedlineJournalInfo/NlmUniqueID")
        date = a.find("Journal/JournalIssue/PubDate")
        year = int(date.findtext("Year") or date.findtext("MedlineDate", "0")[:4])
        vol,issue=[a.findtext("Journal/JournalIssue/"+k,"") for k in ["Volume","Issue"]]
        pages=a.findtext("Pagination/MedlinePgn","")
        supp=bool(re.search(r"(?i)suppl",vol+" "+issue))
        types = {x.text for x in a.findall("PublicationTypeList/PublicationType")}
        title = value(a.find("ArticleTitle"))
        abstract = " ".join(
            value(x) for x in a.findall("Abstract/AbstractText")
        ).strip()
        doi = next(
            (
                x.text.lower()
                for x in a.findall("ELocationID")
                if x.get("EIdType") == "doi" and x.text
            ),
            "",
        )
        doi = article.findtext(
            "PubmedData/ArticleIdList/ArticleId[@IdType='doi']", doi
        ).lower()
        doc = title + " " + abstract
        reason = next(
            (
                label
                for condition, label in [
                    (journal != "8109053", "journal"),
                    (not 2006 <= year <= 2025, "year"),
                    (a.find("Language[.='eng']") is None, "language"),
                    (not abstract, "missing"),
                    (bool(types & excluded), "type"),
                    (len(abstract.split()) < 50, "short"),
                ]
                if condition
            ),
            "included",
        )
        rows.append(
            dict(
                pmid=pmid, volume=vol,issue=issue,pages=pages,supplement=supp,
                year=year,
                doi=doi,
                types="|".join(sorted(types)),
                reason=reason,
                words=len(abstract.split()),
                combined_pass=len(doc.split()) >= 50 and len(doc) >= 200,
                title=title,
                abstract=abstract,
            )
        )
d = pd.DataFrame(rows).sort_values(["year", "pmid"]).reset_index(drop=True)
assert set(d.pmid) == set(ids) and d.pmid.is_unique
for k in ["title", "doi", "abstract"]:
    s = d[k].str.lower().str.replace(r"\W+", "", regex=True)
    d[k + "_flag"] = s.ne("") & s.duplicated(False)
eligible = d.reason.eq("included")
key = d.title.str.lower().str.replace(r"\W+", "", regex=True)
duplicate = d[eligible & d.doi.ne("")].assign(key=key).duplicated(["doi", "key"])
d.loc[duplicate[duplicate].index, "reason"] = "duplicate"
d.loc[d.reason.eq("included") & d.supplement,"reason"]="supplement"
print(d.reason.value_counts(),d[d.supplement].groupby("reason").size())
print(d.loc[d.pages.str.match(r"^S[0-9]") & ~d.supplement,["pmid","volume","issue","pages"]].head(10))
print(d[d.reason == "duplicate"][["pmid", "doi"]])
d.drop(columns=["abstract", "title"]).to_csv(R / "screen.csv", index=False)
c = d[d.reason == "included"]
c.to_json(P / "corpus.jsonl", orient="records", lines=True)
c.groupby("year").size().rename("eligible").to_csv(R / "annual.csv")
print(
    len(ids),
    len(d),
    d.reason.value_counts(),
    d.groupby("reason").combined_pass.sum(),
    c.filter(like="_flag").sum(),
    c.year.value_counts().sort_index(),
)
