from docx import Document
from docx.shared import Pt,Inches,RGBColor
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH as A
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import json,csv,os
from pathlib import Path
D=Document();sec=D.sections[0];sec.page_width=Pt(612);sec.page_height=Pt(792)
sec.left_margin=sec.right_margin=Pt(54);sec.top_margin=Pt(53);sec.bottom_margin=Pt(50);sec.header_distance=Pt(25);sec.footer_distance=Pt(24)
T='Times New Roman';H=T
def el(tag,**kw):
 e=OxmlElement('w:'+tag)
 for k,v in kw.items():e.set(qn('w:'+k),str(v))
 return e
def fmt(p,line=12,after=0,before=0,align=A.LEFT):
 f=p.paragraph_format;f.line_spacing=Pt(line);f.space_after=Pt(after);f.space_before=Pt(before);p.alignment=align;f.widow_control=True
 return p
def run(p,s,sz=10,b=False,font=T,it=False):
 x=p.add_run(str(s));x.font.name=font;x.font.size=Pt(sz);x.bold=b;x.italic=it;x.font.color.rgb=RGBColor.from_string('151515')
 return x
def line(p,where):
 b=el('pBdr');b.append(el(where,val='single',sz=6,space=4,color='252525'));p._p.get_or_add_pPr().append(b)
p=fmt(sec.header.paragraphs[0],11,align=A.RIGHT);run(p,'Pediatric orthopaedic research in JPO     2006–2025',8,False,H);line(p,'bottom')
p=fmt(sec.footer.paragraphs[0],11);p.paragraph_format.tab_stops.add_tab_stop(Pt(489));run(p,'Research draft     •     Regular issues of the Journal of Pediatric Orthopaedics, 2006–2025',8,False,H);p.add_run('\t');p._p.append(el('fldSimple',instr='PAGE'))
def cap(i,s,fig=False,br=False):
 p=fmt(D.add_paragraph(),11.6,7,7 if fig else 0)
 if br:p.paragraph_format.page_break_before=True
 run(p,('Fig. ' if fig else 'Table ')+str(i)+'   ',9.3,True)
 run(p,s,9.3);p.paragraph_format.keep_with_next=not fig
def note(s,space=0):
 p=fmt(D.add_paragraph(),10.6,space,5,align=A.JUSTIFY);run(p,s,8.8)
def tab(head,rows,ww,fs=9,pad=3,ls=10.5,nums=()):
 t=D.add_table(rows=0,cols=len(ww));t.autofit=False;t.alignment=WD_TABLE_ALIGNMENT.CENTER
 assert sum(ww)==504,sum(ww)
 for col,w in zip(t.columns,ww):col.width=Pt(w)
 pr=t._tbl.tblPr
 bd=el('tblBorders')
 for k in ['top','left','bottom','right','insideH','insideV']:bd.append(el(k,val='single' if k in ['top','bottom'] else 'nil',sz=6,color='222222'))
 pr.append(bd)
 m=el('tblCellMar')
 for k,v in [('top',pad),('bottom',pad),('left',2.8),('right',2.8)]:m.append(el(k,w=round(v*20),type='dxa'))
 pr.append(m)
 for j,row in enumerate([head]+rows):
  rr=t.add_row();rp=rr._tr.get_or_add_trPr();rp.append(el('cantSplit'))
  if not j:rp.append(el('tblHeader'))
  for k,(c,v,w) in enumerate(zip(rr.cells,row,ww)):
   c.width=Pt(w);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP
   if not j:
    e=el('tcBorders');e.append(el('bottom',val='single',sz=5,color='222222'));c._tc.get_or_add_tcPr().append(e)
   p=fmt(c.paragraphs[0],ls,align=A.CENTER if k in nums else A.LEFT)
   run(p,v,fs,False)
 return t
for b in D.styles['Title'].element.xpath('./w:pPr/w:pBdr'): b.getparent().remove(b)
sec._sectPr.insert_element_before(el('lnNumType',countBy=1,distance=230,restart='continuous'),'w:pgNumType','w:cols','w:docGrid')
D.styles['Normal'].font.name=T
D.styles['Normal'].font.size=Pt(12)
def prose(text,lead='',level=0,br=False):
 p=fmt(D.add_paragraph(style='Heading '+str(level) if level else 'Normal'))
 f=p.paragraph_format
 f.line_spacing=2.0
 f.page_break_before=br
 f.keep_with_next=bool(level)
 if lead:run(p,lead+'  ',12,True)
 run(p,text,13 if level==1 else 12,bool(level))
def heading(s):prose(s,level=2)
title='Two Decades of Research in the Journal of Pediatric Orthopaedics: A Machine Learning Analysis of 3,902 Publications From 2006 to 2025'
p=fmt(D.add_paragraph(style='Title'))
p.paragraph_format.line_spacing=2.0
p.paragraph_format.keep_with_next=True
run(p,title,16,True)
prose('Abstract',level=1)
for line_text in Path('manuscript/abstract.txt').read_text().strip().splitlines():
 lead,txt=line_text.split('|',1)
 prose(txt,lead)
prose('Methods',level=1,br=True)
heading('Data acquisition and preprocessing')
prose('We searched PubMed on December 30, 2026, using the National Center for Biotechnology Information Entrez Programming Utilities. We combined the journal abbreviation J Pediatr Orthop and the print and electronic International Standard Serial Numbers (0271-6798 and 1539-2570) with the OR operator. We searched two publication date intervals, 2006–2015 and 2016–2025, removed repeated PubMed identifiers (PMIDs), and verified the National Library of Medicine journal identifier (8109053) to distinguish the Journal of Pediatric Orthopaedics (JPO) from its companion journal, Part B.')
prose('We assigned each publication to its journal issue year. A first pass through the PubMed XML left 243 records without a numeric year because the issue date appeared in the free-text MedlineDate field. We recovered the year from that field and matched each digital object identifier (DOI) to the publisher’s metadata in Crossref. The print year, volume, and issue agreed for all 243 records. We corrected the missing year assignments before screening and retained the original dates and verification results in a record-level audit file.')
prose('Eligible articles appeared in 2006–2025 issues, were published in English, and had abstracts of at least 50 words. We excluded editorials, letters, comments, published errata, retracted publications, retraction notices, news items, biographies, and personal narratives. We flagged repeated titles, DOIs, and abstracts. When both the DOI and the title matched after normalization of title case, punctuation, and spacing, we retained the first record in issue-year and PMID order. Supplementary Table S1 lists each included article’s PMID, DOI when available, issue year, title, and PubMed link.')
prose('We excluded journal supplements identified by a supplement designation in the volume or issue field. We also checked for S-prefixed page numbers outside these records. We applied this exclusion after the original eligibility and duplicate checks to quantify its incremental effect. We refitted the model on regular-issue articles only.')
prose('We combined each title with all abstract sections in their original order, omitted XML section labels, and standardized whitespace. We retained stopwords and unstemmed words during semantic encoding.')
heading('Topic modeling pipeline')
prose('We applied BERTopic to the entire 20-year corpus so that the same topics could be tracked across years. We encoded each title and abstract using the abstract-only PubMedBERT model. For documents exceeding the 512-token limit, we used consecutive, nonoverlapping windows of up to 510 content tokens and 2 special tokens. Within each window, we averaged the final hidden states of all nonpadding tokens and normalized the vector. We then weighted each window by its number of content tokens and normalized the combined 768-dimensional vector.')
prose('Uniform Manifold Approximation and Projection (UMAP) reduced the embeddings to 5 dimensions using cosine distance, 10 neighbors, a minimum distance of 0, and random seed 42. Hierarchical Density-Based Spatial Clustering of Applications with Noise (HDBSCAN) used a minimum cluster size of 20, a minimum sample count of 5, and excess-of-mass cluster selection. We allowed the number of topics to emerge from the data and retained unassigned articles under label −1.')
prose('We ranked individual words and word pairs using class-based term frequency–inverse document frequency after excluding English and study-specific stopwords. For each topic, we selected the 15 articles closest to the mean topic embedding by cosine similarity. An artificial intelligence (AI)–assisted assessment used the top 10 terms, representative titles, and distinctive terms in representative titles and abstracts to assign provisional labels. The study team independently reviewed the overlapping fracture topics in the initial analysis and recommended combining fracture reduction and fixation (original Topic 00) with fracture care and casting (original Topic 10).')
prose('Because refitting changes cluster identifiers, we linked articles across analyses by PMID. We restricted each original topic to eligible articles in regular issues and selected the new cluster with the greatest Jaccard overlap. These were clusters 0 and 9 in the refitted model. We combined their complete memberships as fracture management and outcomes and recalculated topic terms, representative articles, annual shares, and statistical tests. We retained the unmerged results for comparison. The team’s decision concerned this pair of topics. Other labels remain provisional.')
heading('Temporal and validation analysis')
prose('For each year, we divided the number of articles assigned to each topic by all eligible publications that year, including unassigned articles. We regressed annual percentage share on calendar year using ordinary least squares. Slopes represent annual changes in percentage points and are reported with 95% confidence intervals (CIs). We applied the Benjamini–Hochberg correction across topic-specific tests and considered an adjusted P value (q) < .05 significant.')
prose('We classified topics with significant positive slopes as Emerging if at least 60% of their articles appeared in 2016–2025 and Hot otherwise. We classified topics with significant negative slopes as Cold and all remaining topics as Stable. We also summarized the distribution of each topic’s articles across five consecutive 4-year intervals.')
prose('We repeated the trend analysis using negative binomial regression with the logarithm of annual eligible publication volume as an offset. We estimated dispersion from Poisson residuals, tested quadratic year terms in separate linear models, and repeated the multiple-testing correction for topics with at least 50 articles. We controlled the false discovery rate separately for each family of tests.')
prose('We assessed coherence by averaging normalized pointwise mutual information (NPMI) for pairs of top terms based on their co-occurrence within documents. Topic diversity was the proportion of unique terms among all top-10 lists. We calculated the Euclidean silhouette score for assigned articles in the 5-dimensional UMAP space. We compared 8 configurations, including the primary model, varying the neighborhood size (10 or 15), minimum cluster size (20 or 30), and seed (42, 7, or 2024). Two additional runs varied the seed with 10 neighbors and a minimum cluster size of 30.')
prose('We compared assignments with the unmerged primary model using the adjusted Rand index (ARI), grouping all unassigned articles together. We also compared the unmerged primary fit with a fit using only the first 512 tokens of each document. To assess the 39 final topics across seeds, we identified the cluster in each alternate seed run at the primary settings that maximized the Jaccard index, defined as the number of articles shared by two clusters divided by the number in their union. In an exploratory analysis, we extended this matching procedure to all 9 alternative fits and compared slope directions without requiring statistical significance. We counted articles containing case-insensitive instances of “survey” and “supracondylar” at the article level as post hoc checks on two provisional labels. We grouped topics into provisional domains and calculated domain shares among assigned articles only.')
prose('We searched titles and abstracts for machine learning, deep learning, neural network, artificial intelligence, large language model, and natural language processing, allowing for hyphenation and plurals. We counted each matching article once. This search measured explicit mentions and did not establish whether authors developed or validated a model.')
prose('Results',level=1)
for txt in Path('manuscript/results.txt').read_text().strip().splitlines():
 if txt.startswith('#'):heading(txt[1:])
 else:prose(txt)
start_tables=len(D.paragraphs)
r=json.load(open('manuscript/topics.json'))
annual=list(csv.DictReader(open('results/annual.csv')))
cum=0;rows=[]
for a in annual:
 cum+=int(a['eligible']);rows.append([a['year'],a['eligible'],f'{cum:,}'])
cap(1,'Annual publication volume in regular issues—Journal of Pediatric Orthopaedics (2006–2025)',br=True)
tab(['Year','Publications (n)','Running total'],rows,[145,178,181],9.4,1.9,10.9,(1,2))
note('Counts exclude supplements and include eligible English-language articles with abstracts of at least 50 words. Publication year refers to the journal issue year. The cumulative total includes articles unassigned by HDBSCAN.',17)
cap(2,'Model parameters and validation metrics—JPO BERTopic analysis')
rows=[
['Total abstracts (n)','3,902','Unique eligible publications after screening'],
['Study period','2006–2025','Twenty complete calendar years'],
['Model clusters (n)','40','Before consolidation of fracture topics'],
['Reported topics (n)','39','After clinical consolidation'],
['Unclustered noise (%)','34.0','1,328 documents without a topic assignment'],
['Coherence (NPMI)','0.1934','Mean document-level association of the top term pairs'],
['Topic diversity','0.7026','274 unique terms among 390 ranked terms'],
['Silhouette score','0.3494','Euclidean separation in the five-dimensional UMAP space'],
['Median topic size (n)','37','Median number of documents per assigned topic'],
['Topic size range (min–max)','21–338','Smallest and largest assigned clusters'],
['UMAP neighbors','10','Neighborhood size for dimensionality reduction'],
['HDBSCAN minimum size','20','Minimum number of documents per cluster'],
['HDBSCAN minimum samples','5','Density parameter for cluster formation']]
tab(['Metric','Value','Interpretation'],rows,[149,74,281],9.1,2.2,10.6,(1,))
note('JPO, Journal of Pediatric Orthopaedics. NPMI, normalized pointwise mutual information. Coherence was calculated from document-level co-occurrence of the 10 highest-ranked terms per topic. The silhouette score was calculated in all assigned articles. The initial eight configurations included the primary model. Two additional runs tested the effect of the random seed at a minimum cluster size of 30.')
def slope(x):return f'{x["slope"]:.4f}'.replace('-','−')
def keys(x):return x['keywords'].replace(' | ',', ')
def qval(x):return '<0.001' if x['q']<.001 else f'{x["q"]:.3f}'
chunks=[(a,min(a+13,len(r))) for a in range(0,len(r),13)]
for j,(start,end) in enumerate(chunks):
 cap(3,'All 39 topics after clinical consolidation—JPO (2006–2025)' if not j else '(continued)   Research topics after clinical consolidation—JPO (2006–2025)',br=True)
 rows=[[x['topic'],x['label'],x['n'],x['class'],x['peak'],slope(x),keys(x)] for x in r[start:end]]
 tab(['Topic\nID','Clinical label','Documents\n(n)','Trend','Peak\nyear','Slope\n(pp/year)','Top 10 keywords'],rows,[31,125,49,49,34,51,165],8.45,2.75,9.7,(0,2,4,5))
 note('Topic IDs begin at 0. Peak year is the first year with the highest article count. Slopes are changes in annual publication share in percentage points per year. Keywords are shown as generated, including abbreviations and joined terms. Clinical labels are provisional.')
for i,group in [(4,'Emerging'),(5,'Cold')]:
 cap(i,('Emerging and hot research topics' if i==4 else 'Declining (cold) research topics')+'—JPO (2006–2025)',br=True)
 group_rows=sorted([x for x in r if x['class']==group or (i==4 and x['class']=='Hot')],key=lambda x:x['slope'],reverse=i==4)
 rows=[[x['label'],x['n'],slope(x)+'\n('+f'{x["low"]:.3f}–{x["high"]:.3f}'.replace('-', '−')+')',qval(x),x['peak'],f'{100*x["recent" if i==4 else "early"]:.1f}',keys(x)] for x in group_rows]
 tab(['Clinical label','Documents\n(n)','Slope\n(95% CI)','FDR-adj.\np value','Peak\nyear','Recent 10-year share (%)' if i==4 else 'Early\nshare (%)','Top keywords'],rows,[109,48,77,44,32,51,143],8.65,3 if i==4 else 3,10.15 if i==4 else 9.8,(1,2,3,4,5))
 note(('Emerging topics had a significant positive slope and at least 60% of their publications in 2016–2025. Recent 10-year share is the percentage of each topic’s publications in that interval. No topic met the Hot criterion.' if i==4 else 'Cold topics had a significant negative slope. Early share is the percentage of each topic’s publications in the first 4-year period (2006–2009).')+' Slopes and 95% confidence intervals are expressed in percentage points per year. The Benjamini–Hochberg procedure controlled the false discovery rate (FDR) across 39 tests. Peak year is the earliest year of maximum count.')
captions=['Document count per research topic—JPO (2006–2025). Bars show the number of articles assigned to each of the 39 topics, ordered by size and colored by trend classification. Unclustered articles (n = 1,328) are omitted.','Temporal trend slopes for all 39 research topics—JPO (2006–2025). Bars show the annual change in publication share in percentage points, ranked from the largest increase to the largest decline. Asterisks indicate significance after Benjamini–Hochberg correction (adjusted p < 0.05).','Publication trends for the 10 largest research topics—JPO (2006–2025). Annual shares use all eligible articles as the denominator, including unclustered articles. Dashed lines indicate Cold topics. Solid lines indicate Emerging or Stable topics.','Temporal evolution of all 39 research topics—JPO (2006–2025). Each cell shows the percentage of a topic’s articles published in the corresponding 4-year interval. Rows sum to 100%. The left strip indicates trend classification. Topics are ordered by classification and then by descending slope.']
captions+=['Selection of publications and analytic workflow. Of the 243 records with free-text issue dates, 202 met eligibility criteria. The 2 records with 2026 issue dates are included in the 134 exclusions for year.','Annual distribution of provisional clinical domains among assigned publications. Each topic contributes to one domain. The denominator excludes unassigned articles and therefore differs from Figures 3 and 4.']
captions=[captions[4],*captions[:4],captions[5]]
for i,caption in enumerate(captions,1):
 p=fmt(D.add_paragraph(),12,align=A.CENTER);p.paragraph_format.line_spacing=1.0;p.paragraph_format.page_break_before=True
 pic=p.add_run().add_picture(f'manuscript/art/Figure_{i}.png',width=Pt(501))
 if pic.height>Pt(614):
  pic.width=int(pic.width*Pt(614)/pic.height);pic.height=Pt(614)
 pic._inline.docPr.set('descr',caption);cap(i,caption,True)
for p in D.paragraphs[start_tables:]:
 p._p.get_or_add_pPr().append(el('suppressLineNumbers'))
D.core_properties.title=title
D.core_properties.author='JPO study team'
D.save('manuscript/JPO_Manuscript.docx')
