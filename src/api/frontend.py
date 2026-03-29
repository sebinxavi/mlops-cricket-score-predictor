IPL_PREDICTION_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>IPL 2026 Score Predictor | sebintech.com</title>
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<style>
:root{--bg:#0a0c14;--sf:#12151f;--sf2:#1a1e2c;--bd:#262d40;--tx:#e8eaf0;--dm:#8890a8;--or:#ff6b1a}
*{margin:0;padding:0;box-sizing:border-box}
body{background:var(--bg);color:var(--tx);font-family:'Outfit',sans-serif}
.nav{background:var(--sf);border-bottom:1px solid var(--bd);padding:.8rem 1.5rem;display:flex;align-items:center;justify-content:space-between}
.nav h1{font-size:1rem;font-weight:700}.nav h1 span{color:var(--or)}
.nav a{color:var(--dm);text-decoration:none;font-size:.8rem;margin-left:1rem}.nav a:hover{color:var(--tx)}
.ctn{max-width:900px;margin:0 auto;padding:1.5rem}
.banner{background:linear-gradient(135deg,#1a1030,#0d1a2a);border:1px solid var(--bd);border-radius:16px;padding:2rem;margin-bottom:1.5rem;text-align:center}
.banner .label{color:var(--dm);font-size:.75rem;text-transform:uppercase;letter-spacing:.1em}
.banner h2{font-size:1.3rem;font-weight:800;margin:.4rem 0}
.banner .venue{color:var(--dm);font-size:.85rem;margin-bottom:1rem}
.score-row{display:flex;justify-content:center;align-items:center;gap:1.5rem}
.team-block{text-align:center;min-width:120px}
.team-block .name{font-size:.9rem;font-weight:700}
.team-block .score{font-size:2.5rem;font-weight:900;line-height:1}
.team-block .range{font-size:.7rem;color:var(--dm);margin-top:.2rem}
.team-block .form-tag{font-size:.72rem;margin-top:.3rem;padding:.15rem .5rem;border-radius:4px;display:inline-block}
.hot{background:rgba(74,222,128,.15);color:#4ade80}
.cold{background:rgba(96,165,250,.15);color:#60a5fa}
.steady{background:rgba(250,204,21,.15);color:#facc15}
.vs-big{font-size:1.5rem;font-weight:800;color:var(--dm)}
.winner-bar{margin-top:1rem;font-size:.85rem;font-weight:600;color:var(--or)}

.tabs{display:flex;gap:.3rem;margin-bottom:1.5rem;border-bottom:1px solid var(--bd)}
.tab{background:none;border:none;color:var(--dm);font-family:inherit;font-size:.85rem;font-weight:600;padding:.5rem 1rem;cursor:pointer;border-radius:8px 8px 0 0;transition:all .2s}
.tab:hover,.tab.active{color:var(--tx);background:var(--sf)}

.match-card{background:var(--sf);border:1px solid var(--bd);border-radius:12px;padding:1rem 1.25rem;margin-bottom:.6rem;display:grid;grid-template-columns:80px 1fr 50px 1fr 120px;align-items:center;gap:.5rem;cursor:pointer;transition:all .15s}
.match-card:hover{border-color:var(--or);transform:translateY(-1px)}
.match-card.today{border-color:var(--or);background:rgba(255,107,26,.03)}
.mc-date{text-align:center;font-size:.75rem}.mc-date .d{font-weight:700;font-size:.85rem}.mc-date .mno{color:var(--dm);font-size:.65rem}
.mc-team{display:flex;align-items:center;gap:.4rem}.mc-team.r{justify-content:flex-end;text-align:right}
.mc-dot{width:8px;height:8px;border-radius:50%;flex-shrink:0}
.mc-name{font-size:.8rem;font-weight:600}
.mc-form{font-size:.6rem}
.mc-vs{text-align:center;color:var(--dm);font-weight:800;font-size:.75rem}
.mc-pred{text-align:center}.mc-score{font-size:1rem;font-weight:800;color:var(--or)}.mc-winner{font-size:.6rem;color:var(--dm)}

.detail{display:none;background:var(--sf);border:1px solid var(--bd);border-radius:12px;padding:1.25rem;margin-top:-.3rem;margin-bottom:.5rem}
.detail.open{display:block}
.detail h3{text-align:center;font-size:1rem;margin-bottom:1rem}
.stat-grid{display:grid;grid-template-columns:1fr 1fr;gap:.75rem}
.stat-box{background:var(--sf2);border-radius:10px;padding:1rem}
.stat-box h4{font-size:.85rem;font-weight:700;margin-bottom:.5rem;display:flex;justify-content:space-between}
.stat-box h4 .total{color:var(--or);font-size:1.1rem}
.stat-row{display:flex;justify-content:space-between;padding:.25rem 0;font-size:.78rem;border-bottom:1px solid var(--bd)}
.stat-row:last-child{border:none}
.stat-row .val{font-weight:600}

.custom{background:var(--sf);border:1px solid var(--bd);border-radius:12px;padding:1.25rem;margin-bottom:1.5rem}
.custom h3{font-size:1rem;font-weight:700;margin-bottom:.75rem}
.sel-row{display:flex;gap:.75rem;flex-wrap:wrap;align-items:end}
.sel-g{flex:1;min-width:150px}
.sel-g label{font-size:.7rem;color:var(--dm);display:block;margin-bottom:.2rem}
.sel-g select{background:var(--sf2);border:1px solid var(--bd);border-radius:8px;color:var(--tx);padding:.5rem;font-family:inherit;font-size:.8rem;width:100%;cursor:pointer}
.sel-g select:focus{outline:none;border-color:var(--or)}
.pbtn{background:var(--or);color:#fff;border:none;border-radius:8px;padding:.55rem 1.5rem;font-family:inherit;font-size:.85rem;font-weight:700;cursor:pointer}
.pbtn:hover{box-shadow:0 4px 15px rgba(255,107,26,.3)}

.footer{text-align:center;padding:2rem;color:var(--dm);font-size:.75rem;border-top:1px solid var(--bd);margin-top:2rem}
.footer a{color:var(--or);text-decoration:none}
.loading{text-align:center;padding:2rem;color:var(--dm)}
.spinner{display:inline-block;width:18px;height:18px;border:2px solid var(--bd);border-top-color:var(--or);border-radius:50%;animation:sp .5s linear infinite}
@keyframes sp{to{transform:rotate(360deg)}}
@media(max-width:700px){.match-card{grid-template-columns:60px 1fr 30px 1fr 80px;font-size:.75rem}.stat-grid{grid-template-columns:1fr}.score-row{gap:.75rem}.team-block .score{font-size:2rem}.sel-row{flex-direction:column}}
</style>
</head>
<body>
<nav class="nav"><h1><span>&#127951;</span> IPL 2026 <span>Predictor</span></h1><div><a href="/docs">API</a><a href="/api/schedule">JSON</a></div></nav>
<div class="ctn">
<div id="banner"></div>
<div class="tabs">
<button class="tab active" onclick="showTab('sched',this)">Schedule & Predictions</button>
<button class="tab" onclick="showTab('cust',this)">Custom Match</button>
</div>
<div id="sched" class="tc"><div class="loading"><div class="spinner"></div> Loading...</div></div>
<div id="cust" class="tc" style="display:none">
<div class="custom"><h3>Custom Match Prediction</h3>
<div class="sel-row"><div class="sel-g"><label>Team 1 (Batting First)</label><select id="t1"></select></div>
<div class="sel-g"><label>Team 2 (Chasing)</label><select id="t2"></select></div>
<div class="sel-g"><label>Venue</label><select id="v"></select></div>
<button class="pbtn" onclick="customPred()">Predict</button></div></div>
<div id="cRes"></div></div>
</div>
<div class="footer">Built by <a href="https://sebintech.com">Sebin</a> &mdash; MLOps Pipeline: Cricsheet &rarr; XGBoost &rarr; FastAPI &rarr; Docker &rarr; AWS &mdash; <a href="/docs">API Docs</a></div>

<script>
const TC={'Chennai Super Kings':'#f9cd05','Mumbai Indians':'#004ba0','Royal Challengers Bengaluru':'#d4213d','Kolkata Knight Riders':'#3a225d','Rajasthan Royals':'#ea1a85','Delhi Capitals':'#0078bc','Punjab Kings':'#ed1b24','Sunrisers Hyderabad':'#ff822a','Gujarat Titans':'#888','Lucknow Super Giants':'#a72056'};
const SH={'Chennai Super Kings':'CSK','Mumbai Indians':'MI','Royal Challengers Bengaluru':'RCB','Kolkata Knight Riders':'KKR','Rajasthan Royals':'RR','Delhi Capitals':'DC','Punjab Kings':'PBKS','Sunrisers Hyderabad':'SRH','Gujarat Titans':'GT','Lucknow Super Giants':'LSG'};
let SD=null;

async function init(){
const[s,t,v]=await Promise.all([fetch('/api/schedule').then(r=>r.json()),fetch('/api/teams').then(r=>r.json()),fetch('/api/venues').then(r=>r.json())]);
SD=s;renderBanner(s);renderSched(s);
const t1=document.getElementById('t1'),t2=document.getElementById('t2'),ve=document.getElementById('v');
t.teams.forEach((x,i)=>{t1.add(new Option(x,x));t2.add(new Option(x,x))});t2.selectedIndex=1;
Object.entries(v.venues).forEach(([k,f])=>ve.add(new Option(k,k)));
}

function formTag(f){if(!f)return'';const c=f.includes('Hot')?'hot':f.includes('Cold')?'cold':'steady';return'<span class="form-tag '+c+'">'+f+'</span>'}
function formClass(f){return f&&f.includes('Hot')?'hot':f&&f.includes('Cold')?'cold':'steady'}

function renderBanner(s){
const today=new Date().toISOString().split('T')[0];
let m=s.matches.find(x=>x.date===today)||s.matches.find(x=>x.date>=today);
if(!m)return;const p=m.predictions;if(!p)return;
const isToday=m.date===today;
document.getElementById('banner').innerHTML='<div class="banner">'
+'<div class="label">'+(isToday?'TODAY':'NEXT MATCH')+' &bull; '+m.date_display+' &bull; Match '+m.match_no+'</div>'
+'<h2>'+m.team1+' vs '+m.team2+'</h2>'
+'<div class="venue">'+m.venue+'</div>'
+'<div class="score-row">'
+'<div class="team-block"><div class="name" style="color:'+TC[m.team1]+'">'+SH[m.team1]+'</div><div class="score">'+p.team1_total+'</div><div class="range">&plusmn;27 runs</div>'+formTag(p.team1_form)+'</div>'
+'<div class="vs-big">VS</div>'
+'<div class="team-block"><div class="name" style="color:'+TC[m.team2]+'">'+SH[m.team2]+'</div><div class="score">'+p.team2_total+'</div><div class="range">&plusmn;27 runs</div>'+formTag(p.team2_form)+'</div>'
+'</div>'
+(p.predicted_winner?'<div class="winner-bar">Predicted: '+p.predicted_winner+' &bull; '+p.closeness+'</div>':'')
+'</div>';
}

function renderSched(s){
const today=new Date().toISOString().split('T')[0];
let h='';
s.matches.forEach((m,i)=>{
const p=m.predictions,isT=m.date===today;
h+='<div class="match-card'+(isT?' today':'')+'" onclick="toggleDet('+i+')">'
+'<div class="mc-date"><div class="mno">M'+m.match_no+'</div><div class="d">'+m.date_display.slice(0,6)+'</div><div>'+m.day.slice(0,3)+'</div></div>'
+'<div class="mc-team"><div class="mc-dot" style="background:'+TC[m.team1]+'"></div><div><div class="mc-name">'+SH[m.team1]+'</div>'+(p?'<div class="mc-form '+formClass(p.team1_form)+'">'+p.team1_form+'</div>':'')+'</div></div>'
+'<div class="mc-vs">VS</div>'
+'<div class="mc-team r"><div><div class="mc-name">'+SH[m.team2]+'</div>'+(p?'<div class="mc-form '+formClass(p.team2_form)+'">'+p.team2_form+'</div>':'')+'</div><div class="mc-dot" style="background:'+TC[m.team2]+'"></div></div>'
+'<div class="mc-pred">'+(p?'<div class="mc-score">'+p.team1_total+' - '+p.team2_total+'</div><div class="mc-winner">'+((p.predicted_winner||'').includes(m.team1)?SH[m.team1]:SH[m.team2])+'</div>':'')+'</div>'
+'</div><div class="detail" id="det-'+i+'"></div>';
});
document.getElementById('sched').innerHTML=h;
}

async function toggleDet(i){
const d=document.getElementById('det-'+i);
if(d.classList.contains('open')){d.classList.remove('open');return}
document.querySelectorAll('.detail.open').forEach(x=>x.classList.remove('open'));
const m=SD.matches[i];
d.innerHTML='<div class="loading"><div class="spinner"></div></div>';
d.classList.add('open');
const r=await fetch('/api/match/predict?team1='+encodeURIComponent(m.team1)+'&team2='+encodeURIComponent(m.team2)+'&venue='+encodeURIComponent(m.venue));
const data=await r.json();
renderDet(d,data);
}

function renderDet(el,d){
let h='<h3>'+d.match+'</h3><p style="text-align:center;color:var(--dm);font-size:.8rem;margin-bottom:1rem">'+d.venue+(d.predicted_winner?' &bull; Predicted: <strong style="color:var(--or)">'+d.predicted_winner+'</strong> &bull; '+d.closeness:'')+'</p><div class="stat-grid">';
['team1','team2'].forEach(k=>{
const t=d[k];if(!t)return;
h+='<div class="stat-box"><h4><span style="color:'+TC[t.team]+'">'+t.team+'</span><span class="total">'+t.predicted_total+'</span></h4>'
+'<div class="stat-row"><span>Confidence range</span><span class="val">'+t.range_low+' - '+t.range_high+'</span></div>'
+'<div class="stat-row"><span>Last 5 matches avg</span><span class="val">'+t.last_5_avg+'</span></div>'
+'<div class="stat-row"><span>Last 10 matches avg</span><span class="val">'+t.last_10_avg+'</span></div>'
+'<div class="stat-row"><span>Career average</span><span class="val">'+t.career_avg+'</span></div>'
+'<div class="stat-row"><span>vs This opponent</span><span class="val">'+t.vs_opponent+' ('+t.vs_opponent_matches+' matches)</span></div>'
+'<div class="stat-row"><span>At this venue</span><span class="val">'+t.at_venue+'</span></div>'
+'<div class="stat-row"><span>Venue avg (2025)</span><span class="val">'+t.venue_avg+'</span></div>'
+'<div class="stat-row"><span>Opp bowling (last 5)</span><span class="val">'+t.opp_bowling+'</span></div>'
+'<div class="stat-row"><span>Form</span><span class="val">'+t.form+'</span></div>'
+'<div class="stat-row"><span>Batting</span><span class="val">'+t.batting+'</span></div>'
+'</div>';
});
h+='</div>';el.innerHTML=h;
}

async function customPred(){
const t1=document.getElementById('t1').value,t2=document.getElementById('t2').value,v=document.getElementById('v').value;
document.getElementById('cRes').innerHTML='<div class="loading"><div class="spinner"></div></div>';
const r=await fetch('/api/match/predict?team1='+encodeURIComponent(t1)+'&team2='+encodeURIComponent(t2)+'&venue='+encodeURIComponent(v));
const d=await r.json();
let h='<div class="banner" style="margin-top:1rem"><div class="label">PREDICTION</div><h2>'+d.match+'</h2><div class="venue">'+d.venue+'</div>'
+'<div class="score-row"><div class="team-block"><div class="name" style="color:'+TC[d.team1.team]+'">'+SH[d.team1.team]+'</div><div class="score">'+d.team1.predicted_total+'</div><div class="range">'+d.team1.confidence_low+'-'+d.team1.confidence_high+'</div>'+formTag(d.team1.form)+'</div>'
+'<div class="vs-big">VS</div>'
+'<div class="team-block"><div class="name" style="color:'+TC[d.team2.team]+'">'+SH[d.team2.team]+'</div><div class="score">'+d.team2.predicted_total+'</div><div class="range">'+d.team2.confidence_low+'-'+d.team2.confidence_high+'</div>'+formTag(d.team2.form)+'</div>'
+'</div>'
+(d.predicted_winner?'<div class="winner-bar">'+d.predicted_winner+' to win &bull; '+d.closeness+'</div>':'')+'</div>';
const el=document.getElementById('cRes');el.innerHTML=h;
const det=document.createElement('div');det.className='detail open';det.style.marginTop='1rem';
renderDet(det,d);el.appendChild(det);
}

function showTab(id,btn){document.querySelectorAll('.tc').forEach(t=>t.style.display='none');document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));document.getElementById(id).style.display='block';btn.classList.add('active')}
init();
</script>
</body>
</html>
"""
