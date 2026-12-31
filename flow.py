"""Render study flow and analysis in two panels."""
from pathlib import Path
import matplotlib.pyplot as plt, pandas as pd
from matplotlib.patches import FancyBboxPatch
from matplotlib import font_manager
for name in ['Arial','Arial Bold']:
 p=Path('/System/Library/Fonts/Supplemental/'+name+'.ttf')
 if p.exists():font_manager.fontManager.addfont(p)
plt.rcParams.update({'font.family':['Arial','DejaVu Sans'],'pdf.fonttype':42})
R=Path('results')
d=pd.read_csv(R/'screen.csv')
r=pd.read_csv(R/'trends.csv')
a=pd.read_csv(R/'assignments.csv')
raw=pd.read_csv(R/'raw_assignments.csv')
c=d.reason.value_counts()
x=r['class'].value_counts()
f,ax=plt.subplots(figsize=(7.2,8.95));f.subplots_adjust(0,0,1,1);ax.set(xlim=(0,720),ylim=(895,0));ax.axis('off')
blue='#DCE6F0';gray='#E8EDF2';green='#DFEADF';red='#F5E7E7';ink='#566474'
def box(cx,cy,w,h,t,color=gray):
 ax.add_patch(FancyBboxPatch((cx-w/2,cy-h/2),w,h,boxstyle='round,pad=0,rounding_size=8',ec='#74849A',fc=color,lw=1))
 ax.text(cx,cy,t,ha='center',va='center',size=9.4,linespacing=1.18,color='#141414')
def arrow(x,y,X,Y):
 ax.annotate('',xy=(X,Y),xytext=(x,y),arrowprops=dict(arrowstyle='-|>',color=ink,shrinkA=0,shrinkB=0,lw=1,mutation_scale=9))
def title(y,t):ax.text(8,y,t,va='center',size=14,weight='bold')
title(20,'A. Study flow')
box(204,83,382,74,'PubMed records retrieved December 30, 2026\nPublication dates from 2006 through 2025\nn = 4,556',blue)
box(204,176,382,62,'Duplicate PMIDs removed (n = 0)\nUnique records (n = 4,556)')
box(204,264,382,64,'Records screened for eligibility\nn = 4,556')
box(563,266,292,153,'Excluded (n = 654)\n2026 issue year (n = 134)\nNo abstract (n = 301)\nExcluded article type (n = 5)\nAbstract <50 words (n = 21)\nJournal supplement (n = 193)',red)
box(204,366,382,85,'Articles analyzed (n = 3,902)\n2006–2015 (n = 1,585)\n2016–2025 (n = 2,317)',green)
for y,z in [(120,145),(207,232),(296,323)]:arrow(204,y,204,z)
arrow(395,264,417,264)
title(461,'B. Analysis pipeline')
left=['Input\n3,902 titles and abstracts\n457 documents required two windows','Semantic embedding\nPubMedBERT (abstract-only)\n768 dimensions per document','Dimensionality reduction\nUMAP, 768 to 5 dimensions\n10 neighbors, cosine distance',f'Density-based clustering\nHDBSCAN, minimum cluster size of 20\n{raw.topic.nunique()-1} clusters, {100*a.topic.eq(-1).mean():.1f}% unassigned']
right=['Topic representation\nClass-based TF–IDF\n10 terms and 15 articles per topic',f'Clinical review and labeling\nFracture management topics combined\n{len(r)} topics for analysis','Temporal modeling, 2006–2025\nAnnual publication share with 95% CIs\nNegative binomial sensitivity analysis',f'Benjamini–Hochberg correction\n{x.get("Emerging",0)} Emerging, {x.get("Hot",0)} Hot, {x.get("Stable",0)} Stable, {x.get("Cold",0)} Cold\n10 clustering configurations']
for cx,lines in [(174,left),(546,right)]:
 for i,line in enumerate(lines):
  y=548+i*99
  box(cx,y,322,80,line,blue if cx==174 and i==0 else green if cx==546 and i==3 else gray)
  if i<3:arrow(cx,y+40,cx,y+59)
ax.plot([335,360,360,546],[845,845,487,487],color=ink,lw=1)
arrow(546,487,546,508)
for ext in ['png','pdf']:f.savefig(R/('01_flow.'+ext),dpi=400)
