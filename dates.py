"""Audit MedlineDate field against publisher-deposited Crossref metadata."""
from collect import P,R,ET,request,subprocess,urllib,json,time
import pandas as pd
records=[]
for f in P.glob('*.xml'):
 for m in ET.parse(f).findall('PubmedArticle/MedlineCitation'):
  i=m.find('Article/Journal/JournalIssue')
  date=i.findtext('PubDate/MedlineDate')
  if date: records.append(dict(pmid=int(m.findtext('PMID')),volume=i.findtext('Volume'),issue=i.findtext('Issue'),medline_date=date))
d=pd.DataFrame(records).merge(pd.read_csv(R/'screen.csv')[['pmid','doi','reason','year']]).sort_values('pmid')
print('missing DOI',d.doi.isna().sum(),flush=True)
bydoi={}
for year in sorted(d.year.unique()):
 p=P/f'crossref-{year}.json'
 if not p.exists():
  time.sleep(1)
  url='https://api.crossref.org/journals/0271-6798/works?'+urllib.parse.urlencode({'filter':f'from-print-pub-date:{year}-01-01,until-print-pub-date:{year}-12-31','rows':1000,'select':'DOI,volume,issue,published-print'})
  b=subprocess.check_output(['curl','-fsSL','--max-time','60','--retry','3',url])
  j=json.loads(b)['message']
  assert len(j['items'])==j['total-results']
  p.write_bytes(b)
 j=json.loads(p.read_bytes())['message']
 print(year,len(j['items']),flush=True)
 for rec in j['items']:bydoi[rec['DOI'].lower()]=rec
for k in ['volume','issue','published-print']:
 d['crossref_'+k]=[bydoi.get(i,{}).get(k,'') for i in d.doi]
d['print_year']=[str(v['date-parts'][0][0]) if v else '' for v in d.pop('crossref_published-print')]
d['match']=(d.print_year==d.year.astype(str))&(d.volume==d.crossref_volume)&(d.issue==d.crossref_issue)
d.to_csv(R/'date_audit.csv',index=False)
print(d.match.value_counts(),d[~d.match].head(8))
