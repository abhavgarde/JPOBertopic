from pathlib import Path
import textwrap
import pandas as pd,numpy as np,matplotlib.pyplot as plt,json
from matplotlib.patches import Patch
from matplotlib.colors import ListedColormap
from matplotlib import font_manager
for font in ['Arial','Arial Bold']:
 if Path("/System/Library/Fonts/Supplemental/"+font+".ttf").exists():font_manager.fontManager.addfont('/System/Library/Fonts/Supplemental/'+font+'.ttf')
plt.rcParams.update({'font.family':['Arial','DejaVu Sans'],'font.size':8.2,'axes.edgecolor':'#cccccc','axes.linewidth':.6,'xtick.major.size':0,'ytick.major.size':0,'axes.axisbelow':True,'pdf.fonttype':42})
R=Path('results')
r=pd.read_csv(R/'topic_summary.csv').set_index('topic')
c=pd.read_csv(R/'counts.csv',index_col=0);c.columns=c.columns.astype(int)
s=c.div(c.sum(axis=1),axis=0)*100
r['peak']=c[r.index].idxmax()
r['early']=c.loc[2006:2009,r.index].sum()/r.n
r['classOrder']=r['class'].map({'Emerging':0,'Hot':1,'Stable':2,'Cold':3})
r=r.sort_values(['classOrder','slope'],ascending=[True,False])
r.reset_index().to_json('manuscript/topics.json',orient='records',double_precision=15)
print(r[['label','peak','class']].head(12))
print(r[r['class']=='Stable'].nlargest(6,'n')[['label','n','q']])
cols={'Emerging':'#2ca02c','Hot':'#e41a1c','Stable':'#4878cf','Cold':'#777777'}
def legend(fig):
 fig.legend(handles=[Patch(color=v,label=k) for k,v in cols.items()],loc='lower center',ncol=4,title='Research trend',frameon=True,fancybox=False,edgecolor='#cccccc',borderpad=.55,columnspacing=1.9,fontsize=8.4,title_fontsize=8.4)
def save(fig,i):
 for ext in ('pdf','png'):fig.savefig(f'manuscript/art/Figure_{i+1}.'+ext,dpi=500,bbox_inches='tight',pad_inches=.045)
 plt.close(fig)
for i in [1,2,4]:
 a=r.sort_values('n',ascending=False) if i==1 else r.sort_values('slope',ascending=False) if i==2 else r
 y=np.arange(len(a));fig,ax=plt.subplots(figsize=(7.25,9.05))
 fig.subplots_adjust(left=.414,right=.965 if i!=4 else .875,bottom=.113,top=.994)
 colors=a['class'].map(cols)
 if i==4:
  v=np.array([c.loc[j:j+3,a.index].sum()/a.n*100 for j in range(2006,2026,4)]).T
  im=ax.imshow(v,aspect='auto',cmap='YlOrRd',vmin=0,vmax=100,interpolation='nearest')
  ax.set_xticks(range(5),[f'{j}–{str(j+3)[-2:]}' for j in range(2006,2026,4)],fontsize=8.3)
  ax.set_xlabel('Time period',fontsize=9)
  ax.imshow(np.arange(len(a)).reshape(-1,1),aspect='auto',cmap=ListedColormap(colors.tolist()),extent=[-.60,-.53,len(a)-.5,-.5],interpolation='nearest')
  ax.set_xlim(-.61,4.5)
  fig.colorbar(im,cax=fig.add_axes([.894,.345,.021,.38]),label='Within-topic publication share (%)')
 else:
  ax.grid(axis='x',color='#ebebeb',linewidth=.45)
  if i==1:
   bars=ax.barh(y,a.n,color=colors,height=.73)
   ax.bar_label(bars,padding=1.6,fontsize=7.4)
   ax.set(xlim=(0,a.n.max()*1.13),xlabel='Number of documents')
  else:
   ax.axvline(0,color='#969696',lw=.65)
   bars=ax.barh(y,a.slope,color=colors,height=.73)
   ax.bar_label(bars,labels=['*' if q<.05 else '' for q in a.q],padding=1,fontsize=9)
   ax.set(xlim=(a.slope.min()*1.18,a.slope.max()*1.18),xlabel='Annual change in publication share (percentage points)')
 ax.set_yticks(y,[textwrap.fill(v,43,break_on_hyphens=False) for v in a.label],fontsize=6.65,linespacing=0.94);ax.set_ylim(len(a)-.35,-.65)
 legend(fig);save(fig,i)
fig,ax=plt.subplots(figsize=(7.3,5.35))
fig.subplots_adjust(left=.10,right=.98,top=.99,bottom=.39)
for j,t in enumerate(r.nlargest(10,'n').index):
 ax.plot(c.index,s[t],label=textwrap.fill(r.at[t,'label'],50,break_on_hyphens=False),marker='o',ms=3,lw=1.35,ls='--' if r.at[t,'class']=='Cold' else '-')
ax.set(xlim=(2005.6,2025.4),ylim=(0,s[r.nlargest(10,"n").index].max().max()*1.1),xlabel='Year',ylabel='Annual publication share (%)')
print('peak',s[r.nlargest(10,'n').index].max().max())
ax.set_xticks([2006,2008,2010,2012,2014,2016,2018,2020,2022,2025])
ax.grid(color='#ebebeb',lw=.55)
fig.legend(loc='lower center',ncol=2,fontsize=6.75,frameon=True,fancybox=False,columnspacing=1.4)
save(fig,3)
from shutil import copyfile
for ext in ['pdf','png']:
 for i,f in [(1,'01_flow'),(6,'06_domains')]:
  copyfile(R/(f+'.'+ext),f'manuscript/art/Figure_{i}.'+ext)
