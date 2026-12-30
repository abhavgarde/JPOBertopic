"""Run from repository root. Local cache is deliberately excluded from Git."""
from pathlib import Path
import subprocess, json, time, hashlib, datetime, urllib.parse
import xml.etree.ElementTree as ET

P = Path("private")
R = Path("results")
for d in P, R:
    d.mkdir(exist_ok=True)


def request(action, **kw):
    url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
        + action
        + ".fcgi?"
        + urllib.parse.urlencode(dict(db="pubmed", tool="jpo_bertopic", **kw))
    )
    time.sleep(0.45)
    return subprocess.check_output(
        ["curl", "-fsSL", "--retry", "5", "--max-time", "100", url]
    )


def collect():
    manifest = R / "search.json"
    if not manifest.exists():
        queries = []
        for start in (2006, 2016):
            term = f'("J Pediatr Orthop"[Journal] OR "0271-6798"[Journal] OR "1539-2570"[Journal]) AND ("{start}/01/01"[PDAT] : "{start+9}/12/31"[PDAT])'
            data = json.loads(
                request("esearch", term=term, retmax=9999, retmode="json")
            )["esearchresult"]
            assert len(data["idlist"]) == int(data["count"]) > 0 and not any(
                data.get("errorlist", {}).values()
            ), data.get("errorlist")
            queries.append(dict(date=str(datetime.date.today()), term=term, **data))
        manifest.write_text(json.dumps(queries, indent=2))
    ids = sorted(
        set(i for q in json.loads(manifest.read_text()) for i in q["idlist"]), key=int
    )
    for j in range(0, len(ids), 180):
        batch = ids[j : j + 180]
        f = P / (hashlib.sha256(",".join(batch).encode()).hexdigest() + ".xml")
        if f.exists():
            continue
        xml = request("efetch", id=",".join(batch), retmode="xml")
        assert sorted(
            el.text
            for el in ET.fromstring(xml).findall("./PubmedArticle/MedlineCitation/PMID")
        ) == sorted(batch)
        f.write_bytes(xml)
        print(j + len(batch), len(ids), flush=True)


if __name__ == "__main__":
    collect()
