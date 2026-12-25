import json,html
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import CACHE, HERE
OUT=os.environ.get('POKEDEX_OUT') or os.path.join(os.path.dirname(HERE),'index.html')
B=json.load(open(os.path.join(CACHE,'built.json')))
TC_COL={'normal':'#9aa0a6','fire':'#f0803c','water':'#4f8bf0','electric':'#e8b800','grass':'#4cae4f','ice':'#5cc8d8','fighting':'#c03028','poison':'#a040a0','ground':'#c8a040','flying':'#8f9fe8','psychic':'#f85888','bug':'#98a820','rock':'#a89030','ghost':'#705898','dragon':'#6038f8','dark':'#554840','steel':'#8a8aa8','fairy':'#ee99ac'}
LCSS='''
:root{--bg:#f6f7fb;--fg:#1d2330;--mut:#5d6780;--line:#d9deea;--card:#eef1f8;--acc:#3a6df0;--chip:#e4e9f4;--bar:#ffffff;--onacc:#fff;color-scheme:light}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#12151c;--fg:#e6e9f2;--mut:#9aa4bf;--line:#2b3244;--card:#1b2030;--acc:#7aa0ff;--chip:#232a3b;--bar:#171b25;--onacc:#0d1220;color-scheme:dark}}
:root[data-theme=dark]{--bg:#12151c;--fg:#e6e9f2;--mut:#9aa4bf;--line:#2b3244;--card:#1b2030;--acc:#7aa0ff;--chip:#232a3b;--bar:#171b25;--onacc:#0d1220;color-scheme:dark}
*,*::before,*::after{box-sizing:border-box}
html,body{margin:0;background:var(--bg);color:var(--fg)}
body{font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
header.top{max-width:1180px;margin:0 auto;padding:16px 16px 0}
header.top h1{font-size:1.6rem;line-height:1.2;margin:4px 0}
.sub{color:var(--mut);margin:0 0 10px}
.legend{color:var(--mut);font-size:.85rem;margin:0 0 10px}
.filters{position:sticky;top:0;z-index:5;background:var(--bar);border-bottom:1px solid var(--line);padding:10px 16px;display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.filters input,.filters select{font:inherit;color:var(--fg);background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:7px 10px;min-width:0}
.filters input{flex:1 1 200px}.filters select{flex:0 1 170px}
#count{color:var(--mut);font-size:.9rem;margin-left:auto}
#listview{max-width:1180px;margin:0 auto;padding:0 16px 40px}
.head,.row{display:grid;grid-template-columns:44px 64px 84px minmax(100px,135px) 78px 1.6fr 1fr 1.3fr;gap:12px;align-items:center;padding:8px 4px;border-bottom:1px solid var(--line)}
.head{color:var(--mut);font-size:.85rem;font-weight:600;position:sticky;top:56px;background:var(--bg);z-index:4}
a.row{color:inherit;text-decoration:none}a.row:hover{background:var(--card)}
.num{color:var(--mut);font-variant-numeric:tabular-nums}
.nm{font-weight:650}.nm small{display:block;color:var(--mut);font-weight:400}
.bs{width:56px;height:56px;image-rendering:pixelated;object-fit:contain}.os{image-rendering:pixelated}
.chips{display:flex;flex-wrap:wrap;gap:4px}
.chip{display:inline-block;background:var(--chip);border:1px solid transparent;border-radius:5px;padding:1px 7px;font-size:.82rem}
.ovc{background:transparent;border:1px dashed var(--mut)}
body:not(.ov) .ovc,body:not(.ov) .ovr,body:not(.ov) .ovonly,body.ov .vonly{display:none!important}
.mode{font:inherit;font-weight:600;padding:7px 14px;border-radius:999px;border:1px solid var(--line);background:var(--bg);color:var(--fg);cursor:pointer;min-height:40px}.mode[aria-pressed=true]{background:var(--fg);border-color:var(--fg);color:var(--bg)}.up{font-size:.7em;margin-left:3px;color:var(--acc)}
.m-o,.md-o{display:none}.m-v{display:contents}body.ov .m-v,body.ov .md-v{display:none}body.ov .m-o{display:contents}body.ov .md-o{display:block}
.vdash{display:none}body:not(.ov) .vdash{display:inline}body:not(.ov) .ovlegend{display:none}
.lart,.artw{display:inline-flex;flex-direction:column;align-items:center;gap:2px}.wart{display:block;font-size:.68rem;color:#c0392b;font-weight:600;white-space:nowrap;text-align:center}.wnote{border-left:3px solid #c0392b;padding-left:8px}.g2{display:block;font-size:.68rem;color:var(--mut);white-space:nowrap;text-align:center}.miss{text-align:center;line-height:1.15;padding:2px}
.none{color:var(--mut)}.note{font-size:.88rem}
.miss{display:inline-flex;align-items:center;justify-content:center;border:1px dashed #c0392b;color:#c0392b;font-size:.7rem;border-radius:4px;background:rgba(192,57,43,.08)}.bsm{width:56px;height:56px}.osm{width:40px;height:40px}
.placeholder{background:repeating-linear-gradient(45deg,transparent 0 8px,rgba(128,128,128,.08) 8px 16px)}
#entryview{max-width:980px;margin:0 auto;padding:0 16px 48px}
.enav{display:flex;gap:8px;align-items:center;justify-content:space-between;padding:10px 16px;margin:0 -16px 6px;border-bottom:1px solid var(--line);flex-wrap:wrap;position:sticky;top:0;z-index:5;background:var(--bar)}
.enav a{color:var(--acc);text-decoration:none;font-weight:600}.enav a[aria-disabled=true]{visibility:hidden}
[hidden]{display:none!important}
.obc{text-align:center}.ob{color:#1a7f37;font-weight:800;font-size:1.15rem}
a.mvl{color:var(--acc);text-decoration:none;font-weight:600}a.mvl:hover{text-decoration:underline}
.mdesc{font-size:1.1rem;margin:.3em 0}
.mlt{border-collapse:collapse}.mlt td,.mlt th{padding:2px 16px 2px 0;text-align:left;vertical-align:middle}
.mlr{display:inline-flex;align-items:center;gap:8px;color:var(--fg);text-decoration:none;font-weight:600}.mlr:hover span{text-decoration:underline}
img.msp{width:40px;height:40px;image-rendering:pixelated;object-fit:contain}
@media(max-width:760px){.head{display:none}.row{grid-template-columns:40px 56px 44px 1fr 28px}.row img.os{max-width:44px;height:auto!important}.row>div:nth-child(n+6){grid-column:1/-1}.filters select{flex:1 1 40%}}
'''
ECSS=B['CSS']
# strip gen's own root/body rules that conflict
import re
ECSS=re.sub(r':root\{--bg:#fff;[^}]*\}','',ECSS)
ECSS=re.sub(r'@media\(prefers-color-scheme:dark\)\{:root:not\(\[data-theme=light\]\)\{[^}]*\}\}:root\[data-theme=dark\]\{[^}]*\}','',ECSS)
ECSS=re.sub(r'body\{margin:0;background:var\(--bg\);color:var\(--fg\);font:[^}]*\}','',ECSS)
ECSS=ECSS.replace('main{max-width:980px;margin:0 auto;padding:16px}','')
opts=lambda L,f=lambda x:x:''.join(f'<option value="{html.escape(x)}">{html.escape(f(x))}</option>' for x in L)
data={'ent':B['ENT'],'order':B['ORDER'],'morder':B['MORDER'],'names':B['NAMES'],'imgs':B['IMGS']}
js=r'''
var DATA=window.__D;var IM=DATA.imgs;
function fill(root){root.querySelectorAll('img[data-i]').forEach(function(im){im.src='data:image/png;base64,'+IM[+im.getAttribute('data-i')];im.removeAttribute('data-i')})}
var LV=document.getElementById('listview'),EV=document.getElementById('entryview'),EB=document.getElementById('entrybody'),BAR=document.getElementById('bar'),INTRO=document.getElementById('intro');
var listScroll=0,listFilled=false;
var lastMon='';
function show(){var h=decodeURIComponent(location.hash.slice(1));
 if(h&&DATA.ent[h]){var isMove=h.indexOf('move-')===0,bk=document.getElementById('back');
  if(isMove&&lastMon){bk.href='#'+lastMon;bk.textContent='← '+DATA.names[lastMon]}else{bk.href='#';bk.textContent='← All Pokémon'}
  if(!isMove)lastMon=h;if(!EV.hidden&&0){} if(EV.hidden)listScroll=window.scrollY;
  EB.innerHTML=DATA.ent[h];fill(EB);var ord=isMove?DATA.morder:DATA.order,i=ord.indexOf(h);
  var p=ord[i-1],n=ord[i+1],pa=document.getElementById('prev'),na=document.getElementById('next');
  if(p){pa.href='#'+p;pa.textContent='← '+DATA.names[p];pa.removeAttribute('aria-disabled')}else pa.setAttribute('aria-disabled','true');
  if(n){na.href='#'+n;na.textContent=DATA.names[n]+' →';na.removeAttribute('aria-disabled')}else na.setAttribute('aria-disabled','true');
  LV.hidden=true;BAR.hidden=true;INTRO.hidden=true;EV.hidden=false;sync();window.scrollTo(0,0);document.title=DATA.names[h]+' · Pokéwilds Pokédex';
  var sec=EB.querySelector('.entry');if(sec)sec.hidden=false;
 }else{EV.hidden=true;LV.hidden=false;BAR.hidden=false;INTRO.hidden=false;if(!listFilled){fill(LV);listFilled=true}document.title='Pokéwilds Pokédex';window.scrollTo(0,listScroll)}}
function vis(el){return el.offsetParent!==null}
function toggleOv(){var on=!document.body.classList.contains('ov'),anc=null,top=0,idx=0;
 if(!EV.hidden){var nav=EV.querySelector('.enav'),nh=nav?nav.getBoundingClientRect().bottom:0;
  var hs=[].slice.call(EB.querySelectorAll('h2')).filter(vis);
  for(var i=0;i<hs.length;i++){var r=hs[i].getBoundingClientRect();if(r.bottom>nh){anc=hs[i].textContent;top=r.top;break}}}
 document.body.classList.toggle('ov',on);try{localStorage.setItem('pwmode',on?'ov':'vanilla')}catch(e){}sync();
 if(anc!==null){var h2=[].slice.call(EB.querySelectorAll('h2')).filter(vis).filter(function(h){return h.textContent===anc})[0];if(h2)window.scrollBy(0,h2.getBoundingClientRect().top-top)}}
function sync(){var on=document.body.classList.contains('ov');document.querySelectorAll('.mode').forEach(function(b){b.setAttribute('aria-pressed',on);b.textContent=on?'Gen3 Overhaul':'Vanilla'});if(typeof filt==='function')filt()}
try{if(localStorage.getItem('pwmode')==='ov')document.body.classList.add('ov')}catch(e){}
var rows=[].slice.call(LV.querySelectorAll('.row')),q=document.getElementById('q'),ft=document.getElementById('ft'),fh=document.getElementById('fh'),ff=document.getElementById('ff'),fob=document.getElementById('fob'),cnt=document.getElementById('count');
function filt(){var o=document.body.classList.contains('ov'),s=q.value.trim().toLowerCase(),t=ft.value,a=fh.value,f=ff.value,ob=fob.value,c=0;
 rows.forEach(function(r){var ok=(!s||r.dataset.n.indexOf(s)>=0)&&(!t||(' '+(o?r.dataset.to:r.dataset.tv)+' ').indexOf(' '+t+' ')>=0)&&(!a||('|'+(o?r.dataset.ho:r.dataset.hv)+'|').indexOf('|'+a+'|')>=0)&&(!f||(' '+(o?r.dataset.fo:r.dataset.fv)+' ').indexOf(' '+f+' ')>=0)&&(!ob||((o?r.dataset.obo:r.dataset.obv)==='1')===(ob==='1'));r.hidden=!ok;if(ok)c++});cnt.textContent=c+' shown'}
[q,ft,fh,ff,fob].forEach(function(e){e.addEventListener('input',filt)});filt();
addEventListener('hashchange',show);show();
'''
page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Pokéwilds Pokédex</title><style>{LCSS}{ECSS}</style></head><body>
<header class="top" id="intro"><h1>Pokéwilds Pokédex</h1><p class="sub">Every Pokémon in Pokéwilds Godot v0.11, read from the game's code and data. Click a Pokémon for its full page. The Vanilla / Gen3 Overhaul button matches the Gen3 Overhaul option in your game.</p>
<p class="legend"><span class="ob">✓</span> = you can get it in this game version (found, event, fossil, evolving or hatching). Location = where you can encounter it. <span class="chip">Forest<b class="up">▲</b></span> = only appears already evolved, when your party outlevels the area. <span class="miss" style="display:inline-flex;width:auto;padding:0 5px">missing art</span> = no art in the game yet. <span class="ovlegend"><span class="chip ovc">Dashed</span> = only possible because of a Gen3 Overhaul evolution. A small "Vanilla" under an overworld sprite = the Gen3 Overhaul has no overworld art for it, so the game shows the original.</span> <span><small class="wart" style="display:inline">Wrong art</small> = the battle sprite is another Pokémon\'s picture; <small class="wart" style="display:inline">Broken art</small> = the game\'s sprite file is squashed into a thin strip (both game bugs).</span></p></header>
<div class="filters" id="bar"><button class="mode" type="button" onclick="toggleOv()" aria-pressed="false" title="Match your game: Vanilla, or with the Gen3 Overhaul option on">Vanilla</button><input id="q" type="search" placeholder="Search name or number" aria-label="Search"><select id="ft" aria-label="Type"><option value="">All types</option>{opts(B['TYPES'],lambda x:x.title())}</select><select id="fh" aria-label="Location"><option value="">All locations</option>{opts(B['AREAS'])}</select><select id="ff" aria-label="Field skill"><option value="">All field skills</option>{opts(B['FMS'])}</select><select id="fob" aria-label="Obtainable"><option value="">Obtainable or not</option><option value="1">Obtainable</option><option value="0">Not obtainable</option></select><span id="count"></span></div>
<main id="listview"><div class="head"><div>No.</div><div>Battle</div><div>Overworld</div><div>Pokémon</div><div>Obtainable</div><div>Location</div><div>Field skills</div><div>Notes</div></div>{B['LIST']}</main>
<div id="entryview" hidden><nav class="enav"><a href="#" id="back">← All Pokémon</a><button class="mode" type="button" onclick="toggleOv()" aria-pressed="false" title="Match your game: Vanilla, or with the Gen3 Overhaul option on">Vanilla</button><span><a id="prev" href="#"></a> &nbsp; <a id="next" href="#"></a></span></nav><div id="entrybody"></div></div>
<script>window.__D={json.dumps(data,separators=(',',':'),ensure_ascii=False)};</script><script>{js}</script></body></html>'''
open(OUT,'w',encoding='utf-8').write(page); print('wrote',OUT)
print(len(page.encode())/1e6,'MB')
