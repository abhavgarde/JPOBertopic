"""Build an offline, aggregate-only topic explorer."""
import json
import pandas as pd
from collect import R
from html import escape

r = pd.read_csv(R / "trends.csv").merge(pd.read_csv("labels.csv"))
s = pd.read_csv(R / "shares.csv", index_col=0)
rep = pd.read_csv(R / "representatives.csv")
for i in r.topic:
    r.loc[r.topic == i, "pmids"] = " ".join(map(str, rep[rep.topic == i].pmid))
r["series"] = [s[str(i)].round(4).tolist() for i in r.topic]
r[r["class"] != r.nb_class].drop(columns="series").to_csv(
    R / "model_disagreements.csv", index=False
)
r.drop(columns="series").to_csv(R / "topic_summary.csv", index=False)
page = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>JPO topic explorer</title>
<style>
body{background:#f2f6f6;color:#143449;font:16px/1.5 system-ui;margin:4vw auto;width:min(94%,1080px)}h1{font-size:clamp(26px,4vw,42px);letter-spacing:-1px;margin:12px 0}h2{font-size:23px}small,b,a{color:#006b65}article,aside{background:white;padding:22px;border-radius:12px}main{display:grid;grid-template-columns:32% 1fr;gap:16px;margin:25px 0}button,input,select{font:inherit;color:inherit;border:1px solid #d7e1e4;padding:10px;background:white;width:100%;text-align:left;border-radius:6px;box-sizing:border-box;margin:2px 0}button{cursor:pointer;font-size:14px}button:hover,button.active{background:#d9eeeb}#list{max-height:560px;overflow:auto}svg{width:100%}a{display:inline-block;margin-right:12px}p{margin:12px 0} @media(max-width:740px){main{display:block}#list{max-height:170px}aside{margin-bottom:12px}}
</style>
<b>JPO &nbsp; / &nbsp; 2006–2025</b><h1>Explore TOPICNUM research topics</h1>
COVERAGE
<main><aside><input id="search" aria-label="Search" placeholder="Find a topic or term"><select id="trend" aria-label="Trend"><option>All trends</option><option>Emerging</option><option>Hot</option><option>Stable</option><option>Cold</option></select><div id="list"></div></aside><article id="detail"></article></main>
<p>Exploratory model. Labels summarize each group and may span multiple conditions. Stable indicates insufficient evidence of a linear change after adjustment for multiple tests. The full article titles and abstracts were used for the primary analysis.</p>
<script>
const data=DATASET, el=id=>document.getElementById(id);
function show(d){
document.querySelectorAll('button').forEach(b=>b.classList.toggle('active',+b.value===d.topic));
const vals=d.series, max=Math.max(1,Math.ceil(Math.max(...vals))), x=i=>45+i*27,y=v=>212-v*185/max;
el('detail').innerHTML=`<small>${d.domain} / Topic ${d.topic}</small><h2>${d.label}</h2><b>${d.n} articles · ${d.class}</b>
<p>Share of all eligible publications each year (%)</p>
<svg viewBox="0 0 590 250" role="img" aria-label="Annual publication shares">
${[0,.5,1].map(t=>`<path stroke="#dce6e8" d="M45 ${y(t*max)}h513"/><text x="5" y="${y(t*max)+5}">${t*max}</text>`).join('')}
<polyline points="${vals.map((v,i)=>x(i)+','+y(v)).join(' ')}" fill="none" stroke="#007970" stroke-width="3"/>
${vals.map((v,i)=>`<circle fill="#007970" cx="${x(i)}" cy="${y(v)}" r="4"><title>${2006+i} · ${v.toFixed(2)}%</title></circle>`).join('')}
${[0,4,9,14,19].map(i=>`<text x="${x(i)}" text-anchor="middle" y="239">${2006+i}</text>`).join('')}</svg>
<p><b>${d.slope.toFixed(3)} percentage points per year</b><br>95% CI ${d.low.toFixed(3)} to ${d.high.toFixed(3)} · q = ${d.q.toPrecision(3)}<br>Negative binomial classification &nbsp; ${d.nb_class}</p>
<p><b>Top terms</b><br>${d.keywords}</p><b>Representative articles on PubMed</b><br>${d.pmids.split(' ').map(i=>`<a href="https://pubmed.ncbi.nlm.nih.gov/${i}/" target="_blank" rel="noopener">${i}</a>`).join(' ')}`;
}
function filter(){
const hits=data.filter(d=>(d.label+' '+d.domain+' '+d.keywords).toLowerCase().includes(el('search').value.toLowerCase())&&(el('trend').value==='All trends'||el('trend').value===d.class));
el('list').replaceChildren();for(const d of hits){let b=document.createElement('button');b.value=d.topic;b.textContent=d.topic+' · '+d.label;b.onclick=()=>show(d);el('list').append(b)}
if(hits.length)show(hits[0]);else el('detail').textContent='No matching topics.';
}
el('search').oninput=filter;el('trend').onchange=filter;filter();
</script></html>"""
(R / "explorer.html").write_text(
    page.replace("TOPICNUM",str(len(r))).replace("COVERAGE",f"{len(pd.read_csv(R/'assignments.csv')):,} eligible publications · {r.n.sum():,} clinically assigned · {len(pd.read_csv(R/'assignments.csv'))-r.n.sum():,} unmatched").replace("DATASET", r.to_json(orient="records", double_precision=15))
)
