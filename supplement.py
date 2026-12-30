import json,csv,collections,pathlib
out=pathlib.Path('data');out.mkdir(exist_ok=True)
root=pathlib.Path('.')
def rows(name):
    with (root/'results'/name).open(newline='') as stream:return list(csv.DictReader(stream))
included=[r for r in rows('screen.csv') if r['reason']=='included']
assigned=rows('assignments.csv')
with (root/'private/corpus.jsonl').open() as stream: docs=[json.loads(line) for line in stream]
def index(records):
    items={str(r['pmid']):r for r in records}
    assert len(items)==len(records)==len(included)
    return items
a,b,c=map(index,[included,assigned,docs])
assert a.keys()==b.keys()==c.keys()
assert collections.Counter(r['year'] for r in included)=={r['year']:int(r['eligible']) for r in rows('annual.csv')}
ids=sorted(a,key=lambda i:(int(a[i]['year']),int(i)))
assert all(i.isdigit() and a[i]['year']==b[i]['year']==str(c[i]['year']) and a[i]['doi']==c[i]['doi'] and c[i]['title'].strip() and c[i]['abstract'].strip() for i in ids)
txt=out/'JPO_included_PMIDs_2006-2025.txt'
txt.write_text('\n'.join(ids)+'\n',encoding='ascii')
table=out/'Supplementary_Table_S1_JPO_included_records.csv'
with table.open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['PMID','DOI','Year','Title','PubMed URL'])
    for i in ids:w.writerow([i,a[i]['doi'],a[i]['year'],c[i]['title'],'https://pubmed.ncbi.nlm.nih.gov/'+i+'/'])
with table.open(encoding='utf-8-sig',newline='') as f:
    saved=list(csv.DictReader(f))
assert [r['PMID'] for r in saved]==txt.read_text().splitlines()==ids
assert all(r['Title']==c[r['PMID']]['title'] for r in saved)
print(len(ids),sum(r['topic']=='-1' for r in assigned),len(saved),sum(r['Title'][0] in '=+-@' for r in saved))
