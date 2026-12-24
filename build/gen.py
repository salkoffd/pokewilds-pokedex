import json,zipfile,re,base64,io,html,sys
from PIL import Image
try: __file__
except NameError: __file__=__GEN_FILE__
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from paths import GAME as P, HERE, CACHE
D=json.load(open(P+'data/pokemon_db.json'))['species']
import megas as _MG; D.update(_MG.load(D))
Z=zipfile.ZipFile(P+'data/gen3_overhaul.pwmod');MJ=json.loads(Z.read('mod.json'));M=MJ['species'];RES=MJ['resources']
import copy
ORIGE={k:copy.deepcopy(v['evolutions']) for k,v in D.items()}
# pokemon_data.gd evolution_rules(): a female Combee evolves into Vespiquen at level 21 (both modes)
ORIGE['combee']=[{'method':'EVOLVE_LEVEL','parameter':'21','species':'vespiquen','female':True}]
ORIG={k:[(e['species'],e['method'],e['parameter']) for e in ORIGE[k]] for k in D}
MODE='base'
CAT=json.load(open(P+'data/source_move_categories.json'));MOVES=json.load(open(P+'data/pokemon_db.json'))['moves']
for k,v in M.items():
    if k in D: D[k].update(v)
src=open(P+'scripts/battle_engine.gd').read()
blk=src[src.index('const TYPE_EFFECT'):]
blk=blk[:blk.index('\n}')]
TC={}
for m in re.finditer(r'"(\w+)": \{([^}]*)\}',blk):
    TC[m.group(1)]={a:float(b) for a,b in re.findall(r'"(\w+)":([\d.]+)',m.group(2))}
TYPES=list(TC)
def name(k): return D[k]['name'].title() if k in D else k.title()
LAST=(16,16)
def img(path,kind,fr=0):
    if not path: return None
    try: im=Image.open(io.BytesIO(Z.read(RES[path]))).convert('RGBA') if path in RES else Image.open(P+path.replace('res://','')).convert('RGBA')
    except Exception: return None
    w,h=im.size
    if kind=='front' and h>w: im=im.crop((0,0,w,w))
    if kind=='over':
        if w==16 and h>=96: im=im.crop((0,16*fr,16,16*fr+16))
        elif w>h: fw=w//6; im=im.crop((fw*fr,0,fw*fr+fw,h))
    global LAST; LAST=im.size
    b=io.BytesIO(); im.save(b,'PNG'); return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
ES=json.load(open(P+'data/evolution_sprites.json'))
def has(p): return bool(p) and (p in RES or __import__('os').path.exists(P+p.replace('res://','')))
G3L_FRONT={'arceus','regigigas','regieleki','regidrago'}
G3L_OW=G3L_FRONT|{'raikou','entei','suicune'}
def frontpath(k):
    if k in G3L_FRONT: return f'res://assets/gen3_legendaries/{k}-front-normal.png'
    if k=='mew': return 'res://assets/original_pokemon/mew/front.png'
    s=D.get(k) or {}
    if has(s.get('front')): return s['front']
    e=ES.get(k,{}).get('normal')
    if has(e): return e
    if k=='unown': return frontpath('unown_a')
def owpath(k):
    if k in G3L_OW: return f'res://assets/gen3_legendaries/{k}-overworld-normal.png'
    s=D.get(k) or {}
    if has(s.get('overworld')): return s['overworld']
    if k=='exeggutor_alolan': return 'res://assets/original_pokemon/exeggutor_alolan/overworld.png'
def pic(k,cls):
    s=D.get(k)
    u=img(frontpath(k),'front') if s else None
    if not u and s: u=img(owpath(k),'over',4)
    return f'<img class="{cls}" src="{u}" alt="{html.escape(name(k))}">' if u else f'<span class="{cls} miss">no art</span>'
def ow(k):
    u=img(owpath(k),'over',4)
    return f'<figure class="ow"><img src="{u}" alt="Overworld sprite">' if u else '<figure class="ow"><span class="miss owm">no overworld art</span>'
def method(e):
    m,p=e['method'],e['parameter']; t=lambda s:s.replace('_',' ').title()
    if e.get('female'): return f'Level {p} (female only)'
    return {'EVOLVE_LEVEL':f'Level {p}','EVOLVE_ITEM':t(p),'EVOLVE_HAPPINESS':'Friendship','EVOLVE_TRADE':'Trade','EVOLVE_TRADEITEM':'Trade holding '+t(p),
     'EVOLVE_LEVELDAY':f'Level {p} (day)','EVOLVE_LEVELNIGHT':f'Level {p} (night)','EVOLVE_MOVE':'Knowing '+t(p),'EVOLVE_LOCATION':'Special location',
     'EVOLVE_NIGHTHOLDITEM':'Night, holding '+t(p),'EVOLVE_DAYHOLDITEM':'Day, holding '+t(p),'EVOLVE_ATTACKGREATER':f'Level {p}, Atk > Def',
     'EVOLVE_DEFENSEGREATER':f'Level {p}, Def > Atk','EVOLVE_ATKDEFEQUAL':f'Level {p}, Atk = Def','EVOLVE_LEVELFEMALE':f'Level {p} (female)',
     'EVOLVE_HASINPARTY':'With '+t(p)+' in party','EVOLVE_LEVELDARKINPARTY':f'Level {p}, Dark type in party','EVOLVE_BEAUTY':'High beauty'}.get(m,t(m))
_isrc=open(P+'scripts/item_data.gd').read()
ITEMSET={n.replace(' ','').replace('_','') for n in re.findall(r'"([A-Z][A-Z0-9 \'\.\-]+)"',_isrc)}
def evo_ok(e):
    if e['method'] not in OKM: return False
    if e['method'] in('EVOLVE_ITEM','EVOLVE_TRADEITEM'): return str(e['parameter']).upper().replace(' ','').replace('_','') in ITEMSET
    return True
OKM={'EVOLVE_LEVEL','EVOLVE_HAPPINESS','EVOLVE_HASINPARTY','EVOLVE_MOVE','EVOLVE_ITEM','EVOLVE_TRADEITEM'}
def edges(k):
    out={};new={}
    for e in (D[k]['evolutions'] if MODE=='ov' else ORIGE[k]):
        if e['species'] in D and e['species']!=k:
            out.setdefault(e['species'],[]).append(method(e)+('' if evo_ok(e) else ' ✕'))
            if (e['species'],e['method'],e['parameter']) not in ORIG[k]: new.setdefault(e['species'],[]).append(method(e))
    r={}
    for t,v in out.items():
        v=list(dict.fromkeys(v)); n=set(new.get(t,[]))
        lab=' / '.join(v); r[t]=(lab, bool(n) and len(n)==len(v))
    return r
PRE={}
def rebuild(mode):
    global MODE
    MODE=mode; PRE.clear()
    for k in D:
        for t in edges(k): PRE.setdefault(t,[]).append(k)
rebuild('base')
def root(k):
    seen={k}
    while PRE.get(k):
        n=next((p for p in PRE[k] if p not in seen),None)
        if not n: break
        seen.add(n); k=n
    return k
FIRST={}
OV='<u>Gen3 Overhaul</u>'
def card(k,cur,hashes):
    a='a' if k in hashes else 'span'
    h=f' href="#{k}"' if k in hashes else ''
    return f'<{a} class="card{" cur" if k==cur else ""}"{h}>{pic(k,"sp")}<b>{html.escape(name(k))}</b><small>#{D[k]["dex"]}</small></{a}>'
def tree(k,cur,hashes,seen,par=None):
    seen.add(k); kids=[]
    if par: FIRST[k]=par
    if not isinstance(seen,dict): pass
    for t,l in edges(k).items():
        if t in seen: kids.append(f'<li><div class="br"><span class="arr"><i>{html.escape(l[0])}</i>{OV if l[1] else ''}</span>{card(t,cur,hashes)}<small class="dup">Also evolves from {html.escape(name(FIRST[t]))}</small></div></li>'); continue
        kids.append(f'<li><div class="br"><span class="arr"><i>{html.escape(l[0])}</i>{OV if l[1] else ''}</span>{tree(t,cur,hashes,seen,k)}</div></li>')
    return f'<div class="node">{card(k,cur,hashes)}'+(f'<ul>{"".join(kids)}</ul>' if kids else '')+'</div>'
def defenses(types):
    cells=[]
    for a in TYPES:
        m=1.0
        for t in types: m*=TC[a].get(t,1.0)
        lab={0:'0',0.25:'¼',0.5:'½',1:'',2:'2',4:'4'}.get(m,str(m))
        cells.append(f'<div class="df"><span class="t-{a.lower()}">{a[:3]}</span><em class="m{str(m).replace(".","_")}">{lab}</em></div>')
    return '<div class="defs">'+''.join(cells)+'</div>'
STAT=['HP','Attack','Defense','Speed','Sp. Atk','Sp. Def']
def sc(v):
    for lim,c in ((30,'#f34444'),(60,'#ff7f0f'),(90,'#ffdd57'),(120,'#a0e515'),(150,'#23cd5e')):
        if v<lim: return c
    return '#00c2b8'
def stats(s):
    # DB order: hp, atk, def, spe, spa, spd
    rows=''.join(f'<tr><th>{n}</th><td>{v}</td><td class="bar"><i style="background:{sc(v)};width:{min(255,v)*0.9:.0f}px"></i></td></tr>' for n,v in [(STAT[i],s['stats'][i]) for i in (0,1,2,4,5,3)])
    return f'<table class="stats">{rows}<tr><th>Total</th><td><b>{sum(s["stats"])}</b></td><td></td></tr></table>'
def moverow(l):
    key=l['move'];nm=key.replace('_',' ').title();m=MOVES.get(key)
    if not m: return f'<tr class="nog"><td>{l["level"]}</td><td>{nm}</td><td colspan="4">not in this version of the game</td></tr>'
    pw=m['power'];cat='Status' if pw==0 else CAT.get(key,'SPECIAL').title()
    acc=m['accuracy']
    return f'<tr><td>{l["level"]}</td><td>{nm}</td><td><span class="ty t-{m["type"].lower()}">{m["type"].title()}</span></td><td><span class="cat c-{cat.lower()}">{cat}</span></td><td>{pw or "—"}</td><td>{acc or "—"}</td></tr>'
def evo_html(k,hashes):
    out={}
    for mode in ('base','ov'):
        rebuild(mode); FIRST.clear(); out[mode]=tree(root(k),k,hashes,set())
    rebuild('base')
    xn='<p class="note">✕ = this evolution never happens in the game. The game only evolves Pokémon by level, friendship, items, knowing a move, or having a certain Pokémon in the party; trade, time-of-day level, stat-based and location evolutions (and misspelled items) never trigger.</p>' if '✕' in out['base']+out['ov'] else ''
    if out['base']==out['ov']:
        return f'<div class="evo">{out["base"]}</div><p class="note">The Gen 3 Overhaul does not change this evolution line.</p>{xn}'
    return f'<p class="note vonly">The Gen3 Overhaul changes this line. Switch the button at the top to Gen3 Overhaul to see it.</p><div class="evo evo-base">{out["base"]}</div><div class="evo evo-ov">{out["ov"]}</div>{xn}'
NOTEMAP={}
OLDNOTES=None
def notes_for(k):
    global OLDNOTES
    if OLDNOTES is None:
        OLDNOTES=json.load(open(os.path.join(HERE,'notes.json'),encoding='utf-8'))
    return OLDNOTES.get(k,[])+EVENT_NOTES.get(k,[])
EVENT_NOTES={
 'volcarona':['Volcarona event battle inside the Ruins, on a pedestal (lvl 60)'],
 'spiritomb':['Odd Keystone in a graveyard: give it 107 LIFE FORCE (harvested from Ghost types) and Spiritomb appears for an event battle (lvl 25)'],
 'banette':['A Banette Poké Doll can lie in a graveyard; touching it starts an event battle (lvl 24)'],
**{k:[f'The Mega form of {b}. Megas can\'t be made by evolving: catch the wild one.'] for k,b in [('mega_venusaur','Venusaur'),('mega_charizard_x','Charizard'),('mega_charizard_y','Charizard'),('mega_blastoise','Blastoise'),('mega_gyarados','Gyarados'),('mega_sharpedo','Sharpedo'),('mega_kangaskhan','Kangaskhan')]},
 'mega_gengar':['The Mega form of Gengar, fought as a boss: 300 HP, catch rate 3, and it knows only Shadow Claw, Night Shade and Lick. Megas can\'t be made by evolving.'],
**{b:[t] for b,t in [('venusaur','A wild Mega Venusaur also lives in a forest, one per world (lvl 70).'),('charizard','A wild Mega Charizard (X or Y) also lives in the volcano, one per world (lvl 70).'),('blastoise','A wild Mega Blastoise also lives on a tidal beach, one per world (lvl 70).'),('gyarados','A wild Mega Gyarados also lives in the water, one per world (lvl 70).'),('sharpedo','A wild Mega Sharpedo also lives in the water, one per world (lvl 70).'),('kangaskhan','A wild Mega Kangaskhan also lives in the desert, one per world (lvl 70).'),('gengar','Mega Gengar is a boss battle in the forest nearest your start, one per world (lvl 70).')]},
 'mimikyu':['A Mimikyu Poké Doll can lie in a graveyard; touching it starts an event battle (lvl 24)'],
}
def where(k):
    import data2 as DD
    es=DD.ENC.get(k,[]); rows='';seenr=set();allov=True
    for e in es:
        if e['route']=='ghost':
            if 'ghost' in seenr: continue
            seenr.add('ghost')
        base=e['via'] or k
        if e.get('time'): t=e['time']
        elif e['route']=='rare' or e['route']=='rod' or e['method'] in ('Fishing',) or DD.HB and e['route'] in ('pkmnmansion1','ruins1_inner'): t='Any time'
        else: t='Day only' if base in DD.HB.DAY else 'Night only' if base in DD.HB.NIGHT else 'Any time'
        tc={'Day only':'td','Night only':'tn'}.get(t,'')
        how=e['method']
        n=[]
        if e['via']:
            pn=DD.party_need(e,k); lv=(f'{pn[0]}+' if pn[0]==pn[1] else f'{pn[0]}+ in lower-level parts of the area; {pn[1]}+ to appear anywhere in it') if pn else ''
            wn=DD.world_note(e,k)
            n.append(f'<b class="up">▲</b> Appears as an evolved wild <a href="#{e["via"]}">{html.escape(name(e["via"]))}</a>. {wn} New ones appear later once your median party level is {lv}.' if pn else f'<b class="up">▲</b> Appears as an evolved wild <a href="#{e["via"]}">{html.escape(name(e["via"]))}</a> when your party outlevels the area')
        if e['ov']: n.append('<u class="ovt">Gen3 Overhaul</u> only possible because of an overhaul evolution')
        allov=allov and e['ov']
        rows+=f'<tr{" class=ovr" if e["ov"] else ""}><td><span class="chip{" ovc" if e["ov"] else ""}">{html.escape(DD.page_area(e))}</span></td><td>{html.escape(how)}</td><td>{f"<span class=\"chip {tc}\">{t}</span>" if tc else t}</td><td>{"<br>".join(n)}</td></tr>'
    extra=''.join(f'<li>{html.escape(NOTEMAP.get(x,x))}</li>' for x in notes_for(k))
    if not rows and not extra: return '<p class="note">No wild encounters. Get it by evolving it, or another way listed on this page.</p>'
    t=f'<table class="wt"><tr><th>Area</th><th>How</th><th>Time</th><th>Notes</th></tr>{rows}</table>' if rows else '<p class="note">No wild encounters.</p>'
    if rows and allov: t='<p class="note vonly">No wild encounters without the Gen3 Overhaul.</p>'+t.replace('<table class="wt">','<table class="wt ovonly">',1)
    return t+(f'<ul class="xn">{extra}</ul>' if extra else '')
TYPE_HARVEST={"BUG":["SILKY THREAD"],"WATER":["HARD SHELL"],"FLYING":["SOFT FEATHER"],"ROCK":["HARD STONE"],"FIRE":["CHARCOAL"],"GRASS":["MIRACLE SEED"],"POISON":["POISON BARB"],"GROUND":["SOFT SAND"],"STEEL":["METAL COAT"],"PSYCHIC":["PSI ENERGY"],"DARK":["DARK ENERGY"],"GHOST":["LIFE FORCE"],"FIGHTING":["BINDING BAND"],"FAIRY":["STARDUST"],"DRAGON":["DRAGON FANG","DRAGON SCALE","DRAGON SCALE","DRAGON SCALE","DRAGON SCALE"],"ICE":["NEVERMELTICE"],"ELECTRIC":["MAGNET"]}
DELI=["NEVERMELTICE","MAGNET","ANCIENTPOWDER","SOFT WOOL","MOOMOO MILK","HARD STONE","MANURE","BERRY JUICE","SOFT SAND","DRAGON FANG","DRAGON SCALE","LIFE FORCE","PSI ENERGY","DARK ENERGY","METAL COAT","SILKY THREAD","HARD SHELL","SOFT FEATHER","CHARCOAL","GRASS","HONEY"]
RARE_L={'articuno','moltres','zapdos','entei','suicune','raikou','arceus','celebi'}
def tharv(types):
    r=[];seen=set()
    for t in types:
        if t in seen: continue
        seen.add(t); r+=TYPE_HARVEST.get(t,[])
    return r
def harvest(k):
    if k in RARE_L: return ['ANCIENTPOWDER']
    r=tharv(D[k]['types'])
    if k in('dratini','dragonair','dragonite'): r=tharv(['DRAGON'])
    if k in('mareep','flaaffy','ampharos'): r=['SOFT WOOL']
    elif k in('beedrill','vespiquen','cutiefly','ribombee') or 'combee' in k: r=['HONEY']
    elif k=='miltank': r=['MOOMOO MILK']
    elif k=='delibird': r=list(DELI)
    elif 'unown' in k: r=['ANCIENTPOWDER']
    elif 'regi' in k or k=='mewtwo': r.append('ANCIENTPOWDER')
    elif k=='shuckle': r=['BERRY JUICE']
    elif k=='sableye':
        r=[]
        for st in ["WATER STONE","FIRE STONE","LEAF STONE","THUNDERSTONE","MOON STONE","SUN STONE","ICE STONE","DAWN STONE","DUSK STONE","SHINY STONE","SWEET APPLE"]: r+=[st,"DARK ENERGY","LIFE FORCE"]
    elif k in('applin','appletun'): r+=['SWEET APPLE']*3
    elif k in('staryu','starmie'): r+=['STAR PIECE']*2
    if not r: r=['MANURE']
    return r
TYPE_HAB={"BUG":["flower|potted"],"WATER":["water"],"FLYING":["tree|bush"],"ROCK":["rock|statue|gym"],"FIRE":["campfire|lava|soot|volcano"],"GRASS":["grass"],"GROUND":["mountain|sand|desert"],"STEEL":["mountain"],"GHOST":["gravestone|green12"],"ICE":["snow"]}
HAB_LABEL={"flower|potted":"Flowers or a potted plant","water":"Water","tree|bush":"A tree or bush","rock|statue|gym":"A rock, statue or gym","campfire|lava|soot|volcano":"A campfire, lava or volcanic ground","grass":"Tall grass","mountain|sand|desert":"Mountain, sand or desert ground","mountain":"Mountain ground","gravestone|green12":"A gravestone or graveyard ground","snow":"Snow","green":"Green (grassy) ground"}
def hab_groups(k):
    r=[]
    for t in D[k]['types']:
        for g in TYPE_HAB.get(t,[]):
            if g not in r: r.append(g)
    if k in('dratini','dragonair','dragonite'): r=['water']
    return r or ['green']
TP='assets/source_0_8_11/tiles/'
HAB_IMG={'green':(TP+'green1.png',16,16),'grass':(TP+'grass2_over.png',16,16),'flower':(TP+'flower2.png',16,16),'potted':(TP+'potted3.png',16,16),'water':(TP+'water2.png',16,16),'tree':(TP+'tree1.png',16,32),'bush':(TP+'bush1_color.png',16,16),'rock':(TP+'rock1_color.png',16,16),'statue':(TP+'statue1.png',16,32),'gym':(TP+'buildings/house_gym1.png',16,32),'campfire':(TP+'campfire1.png',16,20),'lava':(TP+'lavafall_sheet1.png',16,16),'soot':(TP+'soot1.png',16,16),'volcano':(TP+'volcano1.png',16,16),'mountain':(TP+'mountain1.png',16,16),'sand':(TP+'sand1.png',16,16),'desert':(TP+'desert1.png',16,16),'gravestone':(TP+'gravestone1.png',16,16),'green12':(TP+'green12.png',16,16),'snow':(TP+'snow1.png',16,16)}
HAB_NAME={'green':'Green ground','grass':'Tall grass','flower':'Flowers','potted':'Potted plant','water':'Water','tree':'Tree','bush':'Bush','rock':'Rock','statue':'Statue','gym':'Gym','campfire':'Campfire','lava':'Lava','soot':'Volcanic soot','volcano':'Volcanic ground','mountain':'Mountain ground','sand':'Sand','desert':'Desert ground','gravestone':'Gravestone','green12':'Graveyard ground','snow':'Snow'}
_HIC={}
def habimg(o):
    if o in _HIC: return _HIC[o]
    p,w,h=HAB_IMG[o]
    rp='res://'+p
    src=io.BytesIO(Z.read(RES[rp])) if rp in RES else P+p
    im=Image.open(src).convert('RGBA').crop((0,0,w,h)); b=io.BytesIO(); im.save(b,'PNG')
    _HIC[o]=f'<figure class="hf"><img src="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}" style="width:{w*3}px;height:{h*3}px" alt=""><figcaption>{HAB_NAME[o]}</figcaption></figure>'
    return _HIC[o]
def likes_html(k):
    g=hab_groups(k)
    items='<span class="and">and</span>'.join('<div class="hg">'+'<span class="or">or</span>'.join(habimg(o) for o in x.split('|'))+'</div>' for x in g)
    return f'<p class="hl">Habitat needed within three tiles:</p><div class="hgs">{items}</div>'
def harvest_html(k):
    r=harvest(k); n=len(r); c={}
    for x in r: c[x]=c.get(x,0)+1
    secs=D[k].get('growth_ticks',9000)/60
    t=f'{secs/60:g} min' if secs>=60 else f'{secs:g} s'
    night=' As a Dark type, it only counts as in its habitat at night, so it only harvests at night.' if 'DARK' in D[k]['types'] else ''
    rows=''.join(f'<tr><td>{x.title()}</td><td>{100*v/n:.0f}%</td></tr>' for x,v in sorted(c.items(),key=lambda z:-z[1]))
    return f'<table class="mv hv"><tr><th>Item</th><th>Chance</th></tr>{rows}</table><p class="note">When in its habitat, Pokémon produce one item about every {t}. Production is twice as fast when sheltered: at least 3 roof tiles and 2 fence tiles within 3 tiles of the Pokémon.{night}</p>'
FM_ORDER=["DIG","POWER","CUT","SMASH","SURF","FLASH","BUILD","CHARM","REPEL","ATTACK","TELEPORT","HEADBUTT","RIDE","FLY","PAINT"]
FM_TYPE={"GROUND":"DIG","ELECTRIC":"POWER","GRASS":"CUT","ROCK":"SMASH","FIRE":"FLASH","FIGHTING":"BUILD","FAIRY":"CHARM","POISON":"REPEL","DARK":"ATTACK","PSYCHIC":"TELEPORT"}
FM_DESC={"DIG":"Dig up the ground for materials, or reshape terrain","POWER":"Powers the fossil machine (only needed once per save). It also lights up the area, but unlike FLASH it does not keep night ghosts away (likely a bug)","CUT":"Cut trees and tall grass for building materials","SMASH":"Break boulders to collect rocks","SURF":"Travel across water","FLASH":"Lights up the area around you, keeping night ghosts away","BUILD":"Build structures","CHARM":"Wild Pokémon in the overworld at or below its level are soothed: they stop chasing you and won't start a fight","REPEL":"Blocks battles with wild Pokémon below its level, both random encounters and walking into one","ATTACK":"Attack in the overworld","TELEPORT":"Warp to a warp tile","HEADBUTT":"Shake trees; a Pokémon may fall out","RIDE":"Ride it to move faster and jump ledges","FLY":"Fly to travel quickly","PAINT":"Paint inside house walls (Smeargle only)"}
def field_skills(k):
    d=D[k]; r=[]
    for t in d['types']:
        m=FM_TYPE.get(t)
        if m and m not in r: r.append(m)
    if 'WATER' in d['types'] and d.get('fully_evolved') and 'SURF' not in r: r.append('SURF')
    for m in d.get('special',[]):
        if m=='PAINT' and k!='smeargle': continue
        if m not in r: r.append(m)
    return [m for m in FM_ORDER if m in r]
def fs_html(k):
    f=field_skills(k)
    if not f: return '<p class="note">None</p>'
    return '<table class="mv fs">'+''.join(f'<tr><td><span class="fsk">{m}</span></td><td>{FM_DESC[m]}</td></tr>' for m in f)+'</table>'
def exp100(g):
    n=100.0
    if g in('GROWTH_FAST','GROWTH_MEDIUM_FAST'): return int(4*n**3/5)
    if g=='GROWTH_MEDIUM_SLOW': return int(6*100**3/5)-15*100**2+100*100-140
    if g=='GROWTH_SLOW': return int(5*n**3/4)
    if g=='GROWTH_ERRATIC': return int(n**3*(160-n)/100)
    if g=='GROWTH_FLUCTUATING': return int(n**3*((n//2)+32)/50)
    return int(n**3)
KNOWN_G=('GROWTH_FAST','GROWTH_MEDIUM_FAST','GROWTH_MEDIUM_SLOW','GROWTH_SLOW','GROWTH_ERRATIC','GROWTH_FLUCTUATING')
def GROWTH(g):
    e=f'{exp100(g):,} exp to reach level 100'
    if g in KNOWN_G: return f'{g.replace("GROWTH_","").replace("_"," ").title()} <small class="mutd">({e})</small>'
    return f'Unknown <small class="mutd">(the Gen 3 Overhaul data says "{html.escape(g)}", which the game does not recognize, so it uses its fallback curve: {e}; a bug)</small>'
_eco=open(P+'scripts/pokemon_ecology.gd').read()
SRC_EVOLVED=re.findall(r'"([a-z0-9_]+)"',re.search(r'SOURCE_EVOLVED_SPECIES := \[(.*?)\]',_eco,re.S).group(1))
SRC_ALIAS={'raichu_alolan':'araichu','exeggutor_alolan':'aexeggutor','marowak_alolan':'amarowak','darumaka_galarian':'gdarumaka','yamask_galarian':'gyamask'}
def temperament(k):
    s=SRC_ALIAS.get(k,k)
    if s in ["ekans","pidgey","spearow","rattata","chansey"]: return 'SKITTISH'
    if s in ["poochyena","sneasel","skarmory","pinsir","tauros","duraludon"]: return 'AGGRESSIVE'
    if s in SRC_EVOLVED and s not in ["bellossom","gardevoir","jumpluff","marill","chansey","blissey","pikachu"]: return 'AGGRESSIVE'
    return 'FRIENDLY'
TEMP_DESC={'FRIENDLY':'Talk to it and it "seems friendly". You can add it to your party without a battle.','SKITTISH':'A battle starts as soon as you talk to it.','AGGRESSIVE':'The first time you talk to it, it warns you it "may attack if provoked". Talk to it again and it attacks.'}
def behavior_html(k):
    b=D[k].get('overworld_behavior',{}); rows=[]
    t=temperament(k)
    if k in RARE_L or k=='mew': rows.append(('Rare spawn','A battle starts as soon as you talk to it.'))
    else: rows.append((t.title(),TEMP_DESC[t]))
    if t=='AGGRESSIVE' and (b.get('aggression',1)>=2 or b.get('lunge')): rows.append(('Chases you','Once provoked, it chases you.'))
    if b.get('flee'): rows.append(('Runs away','Moves away from you when you get close.'))
    if b.get('swim_only'): rows.append(('Water only','Only moves in water.'))
    if b.get('stationary'): rows.append(('Stays put','Does not wander.'))
    return '<table class="mv fs">'+''.join(f'<tr><td><b>{a}</b></td><td>{c}</td></tr>' for a,c in rows)+'</table>'
GR={'GENDER_F0':'100% male','GENDER_F12_5':'87.5% male, 12.5% female','GENDER_F25':'75% male, 25% female','GENDER_F50':'50% male, 50% female','GENDER_F75':'25% male, 75% female','GENDER_F100':'100% female','GENDER_UNKNOWN':'Genderless'}
EGN={'EGG_FIELD':'Field','EGG_NONE':'Undiscovered','EGG_BUG':'Bug','EGG_MINERAL':'Mineral','EGG_WATER1':'Water 1','EGG_WATER2':'Water 2','EGG_WATER3':'Water 3','EGG_AMORPHOUS':'Amorphous','EGG_FLYING':'Flying','EGG_FAIRY':'Fairy','EGG_HUMANLIKE':'Human-Like','EGG_HUMANSHAPE':'Human-Like','EGG_GRASS':'Grass','EGG_PLANT':'Grass','EGG_MONSTER':'Monster','EGG_DRAGON':'Dragon','EGG_DITTO':'Ditto'}
def breeding_html(k):
    d=D[k]; g=d['gender_ratio']; groups=list(dict.fromkeys(d['egg_groups']))
    gtxt=GR.get(g)
    bug=''
    if gtxt is None: gtxt='Genderless'; bug=f' <small class="mutd">(the data says "{html.escape(g)}", which the game does not recognize, so it is treated as genderless; probably a bug)</small>'
    genderless=gtxt in('Genderless','100% male','100% female')
    if 'EGG_NONE' in groups: can='Cannot breed, not even with Ditto.'
    elif 'EGG_DITTO' in groups: can='Breeds with any Pokémon that can breed. The egg is the partner\'s species.'
    elif genderless: can='Only with Ditto.'
    else: can=f'With another {html.escape(name(k))} of the opposite gender, or with Ditto.'
    bf=[b['species'] for b in d.get('base_forms',[]) if b['species'] in D]
    hatch=f'<tr><th>Eggs hatch into</th><td>{", ".join(html.escape(name(x)) for x in bf)}</td></tr>' if bf and 'EGG_NONE' not in groups else ''
    steps=f'<tr><th>Steps to hatch</th><td>{max(1,int(d.get("egg_cycles",20)))*16} <small class="mutd">(RIDE counts, FLY does not)</small></td></tr>' if 'EGG_NONE' not in groups else ''
    eg=', '.join(EGN.get(x,x.title()) for x in groups)
    return f'''<table class="kv"><tr><th>Gender</th><td>{gtxt}{bug}</td></tr><tr><th>Can breed</th><td>{can}</td></tr>{hatch}{steps}<tr><th>Egg groups</th><td>{eg}</td></tr></table><p class="note">Breeding across species isn't implemented yet. Egg groups only affect which Pokémon can become friends (two deployed Pokémon of different species that share an egg group may become friends and wander together), and the Undiscovered group can't breed at all.</p>'''
def entry(k,hashes):
    s=D[k]; T=s['types']
    chips=''.join(f'<span class="ty t-{t.lower()}">{t.title()}</span>' if t in TC else f'<span class="ty badty" title="Not a real type in the game">{html.escape(t)}</span>' for t in T)
    badt=[t for t in T if t not in TC]
    if badt: chips+=f' <small class="mutd">("{html.escape(badt[0])}" comes from a typo in the Gen 3 Overhaul data. The game doesn\'t recognize it, so it has no effect: no weaknesses, resistances or same-type bonus. In practice this Pokémon is pure {T[0].title()}.)</small>'
    
    mv=''.join(moverow(l) for l in s['learnset'] if l['move'] in MOVES)
    return f'''<section class="entry" id="e-{k}"><h1>{html.escape(name(k))}</h1><div class="hero">{pic(k,"art")}<table class="kv">
<tr><th>National №</th><td>{s["dex"]}</td></tr><tr><th>Type</th><td>{chips}</td></tr><tr><th>Height</th><td>{s["height_m"]} m</td></tr><tr><th>Weight</th><td>{s["weight_kg"]} kg</td></tr><tr><th>Catch rate</th><td>{s["catch_rate"]} <small class="mutd">(out of 255; higher is easier)</small></td></tr><tr><th>Growth rate</th><td>{GROWTH(s["growth_rate"])}</td></tr></table>{ow(k)}<figcaption>Overworld</figcaption></figure></div>
<h2>Field skills</h2>{fs_html(k)}<h2>Base stats</h2>{stats(s)}<h2>Type defenses</h2>{defenses(T)}
<h2>Evolution chart</h2>{evo_html(k,hashes)}<h2>Where to find</h2>{where(k)}<h2>Harvest</h2>{likes_html(k)}{harvest_html(k)}<h2>Level-up moves</h2><table class="mv"><tr><th>Lv</th><th>Move</th><th>Type</th><th>Cat.</th><th>Power</th><th>Acc.</th></tr>{mv}</table><h2>Overworld behavior</h2>{behavior_html(k)}<h2>Breeding</h2>{breeding_html(k)}</section>'''
CSS='''
.badty{background:transparent!important;color:#c0392b!important;border:1px dashed #c0392b}
.fsk{display:inline-block;padding:1px 8px;border-radius:5px;background:var(--chip);color:var(--fg);font-size:12px;font-weight:700}.mutd{color:var(--mut);font-size:12px}
.hgs{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:4px 0 10px}.hg{display:flex;align-items:center;gap:6px;padding:6px 10px;border:1px solid var(--line);border-radius:10px;background:var(--card)}
.hf{margin:0;text-align:center}.hf img{image-rendering:pixelated;display:block;margin:0 auto}.hf figcaption{font-size:11px;color:var(--mut);margin-top:2px}.or{font-size:11px;color:var(--mut)}.and{font-size:12px;font-weight:700;color:var(--mut)}
.chip{display:inline-block;background:var(--card);border:1px solid var(--line);border-radius:4px;padding:1px 7px;font-size:.85rem}.ovc{background:transparent;border:1px dashed var(--mut)}
.td{background:#ffe9a8;color:#5a4300;border-color:#ffe9a8}.tn{background:#2b3560;color:#dfe5ff;border-color:#2b3560}.up{font-size:.75em;color:var(--acc)}
.wt{border-collapse:collapse}.wt td,.wt th{padding:4px 16px 4px 0;text-align:left;vertical-align:top}.wt td:last-child{font-size:13px;color:var(--mut)}.ovt{text-decoration:none;font-weight:700;color:var(--acc);font-size:11px}.xn{margin:8px 0 0;padding-left:18px}
.evo-ov{display:none}body.ov .evo-ov{display:block}body.ov .evo-base{display:none}
.ovbtn{font:inherit;padding:6px 14px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--fg);cursor:pointer;margin:4px 0 8px}.ovbtn[aria-pressed=true]{background:var(--acc);border-color:var(--acc);color:#fff}
.note{color:var(--mut);font-size:13px}.mv td,.mv th{padding:3px 14px 3px 0}.mv .ty{font-size:11px;padding:0 8px}.nog{color:var(--mut)}.nog td[colspan]{font-style:italic}
.cat{font-size:12px;font-weight:700}.c-physical{color:#d9622b}.c-special{color:#3a6df0}.c-status{color:var(--mut)}
:root{--bg:#fff;--fg:#1d2330;--mut:#66708a;--line:#d9deea;--card:#f4f6fb;--acc:#3a6df0}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#14171f;--fg:#e6e9f2;--mut:#98a2bd;--line:#2b3244;--card:#1d2230;--acc:#7aa0ff}}:root[data-theme=dark]{--bg:#14171f;--fg:#e6e9f2;--mut:#98a2bd;--line:#2b3244;--card:#1d2230;--acc:#7aa0ff}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif}
main{max-width:980px;margin:0 auto;padding:16px}
h1{margin:.2em 0}h2{margin:1.6em 0 .5em;border-bottom:1px solid var(--line);padding-bottom:4px}
.hero{display:flex;gap:24px;flex-wrap:wrap;align-items:center}
.art{width:160px;height:160px;image-rendering:pixelated;object-fit:contain;background:var(--card);border-radius:10px;padding:8px;box-sizing:border-box}
.ow{margin:0 0 0 12px;text-align:center}.ow img{width:96px;height:96px;image-rendering:pixelated;background:var(--card);border-radius:10px;padding:8px;box-sizing:border-box}.ow figcaption{font-size:11px;color:var(--mut)}.owm{width:96px;height:96px}
.hero .kv{max-width:470px}.kv th{text-align:left;padding:3px 14px 3px 0;color:var(--mut);font-weight:500}
.ty{display:inline-block;padding:1px 10px;margin-right:4px;border-radius:4px;color:#fff;font-size:12px;font-weight:700;text-transform:uppercase}
.stats{border-collapse:collapse;width:auto}.stats th{text-align:left;width:64px;color:var(--mut);font-weight:500}.stats td{padding:2px 6px;text-align:right;width:34px}.stats td.bar{text-align:left}
.bar{width:60%}.bar i{display:block;height:10px;border-radius:5px;background:var(--acc)}
.defs{display:grid;grid-template-columns:repeat(auto-fill,minmax(52px,1fr));gap:4px;max-width:700px}
.df{border-radius:4px;background:var(--card);overflow:hidden;text-align:center;font-size:11px;font-weight:700;color:#fff}.df span{display:block;padding:2px 0;text-transform:uppercase}
.df em{display:block;font-style:normal;background:var(--card);color:var(--fg);padding:3px 0;min-height:1.4em}
.m2_0{background:#3ca55c!important;color:#fff!important}.m4_0{background:#1f7a3d!important;color:#fff!important}
.m0_5{background:#d9534f!important;color:#fff!important}.m0_25{background:#a62f2c!important;color:#fff!important}.m0_0{background:#222!important;color:#fff!important}
/* evolution tree */
.evo{overflow-x:auto;padding:8px 0}
.node{display:flex;align-items:center}
.node>ul{list-style:none;margin:0;padding:0 0 0 16px;display:flex;flex-direction:column;position:relative}
.node>ul::before{content:"";position:absolute;left:0;top:50%;width:16px;border-top:2px solid var(--mut)}
.node>ul>li{position:relative;padding:6px 0 6px 0}
.br{display:flex;align-items:center}.dup{margin-left:8px;width:90px;white-space:normal;line-height:1.2}
.arr{display:flex;flex-direction:column;align-items:center;justify-content:center;min-width:92px;padding:0 6px;position:relative}
.arr i{font-style:normal;font-size:11px;color:var(--mut);text-align:center;line-height:1.2;max-width:92px;margin-bottom:2px}
.arr u{text-decoration:none;font-size:10px;font-weight:700;color:var(--acc);margin-bottom:2px}
.arr::after{content:"";display:block;width:100%;height:2px;background:var(--mut);margin-top:0}
.arr::before{content:"";position:absolute;right:4px;bottom:-4px;border:5px solid transparent;border-left:8px solid var(--mut);border-right:0;margin-bottom:0;transform:translateY(-1px)}
.node>ul>li::before{content:"";position:absolute;left:0;top:0;bottom:0;border-left:2px solid var(--mut)}
.node>ul>li:first-child::before{top:50%}.node>ul>li:last-child::before{bottom:50%}.node>ul>li:only-child::before{display:none}
.node>ul>li{padding:6px 0}
.card{display:flex;flex-direction:column;align-items:center;width:84px;padding:6px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--fg);text-decoration:none;text-align:center;flex:none}
a.card:hover{border-color:var(--acc)}.card.cur{border-color:var(--acc);box-shadow:0 0 0 2px var(--acc) inset}
.sp{width:64px;height:64px;image-rendering:pixelated;object-fit:contain}.card b{font-size:12px}.card small,.dup{font-size:10px;color:var(--mut)}
.miss{display:flex;align-items:center;justify-content:center;font-size:10px;color:#b33;border:1px dashed #b33;border-radius:6px}
.mv{border-collapse:collapse}.mv td,.mv th{padding:2px 14px 2px 0;text-align:left}.nav{display:flex;justify-content:space-between}
'''
TC_COL={'normal':'#9aa0a6','fire':'#f0803c','water':'#4f8bf0','electric':'#e8b800','grass':'#4cae4f','ice':'#5cc8d8','fighting':'#c03028','poison':'#a040a0','ground':'#c8a040','flying':'#8f9fe8','psychic':'#f85888','bug':'#98a820','rock':'#a89030','ghost':'#705898','dragon':'#6038f8','dark':'#554840','steel':'#8a8aa8','fairy':'#ee99ac'}
CSS+=''.join(f'.t-{t}{{background:{c}}}' for t,c in TC_COL.items())
def web(k):
    allseen=set()
    for mode in ('base','ov'):
        rebuild(mode); st=[root(k)]; seen=set()
        while st:
            x=st.pop()
            if x in seen: continue
            seen.add(x); st+=list(edges(x))
        allseen|=seen
    rebuild('base'); return allseen
def build(keys,out):
    allk=[];[allk.append(x) for k in keys for x in sorted(web(k),key=lambda z:D[z]['dex']) if x not in allk]
    nav=keys;keys=allk
    hashes=set(keys)
    body=''.join(entry(k,hashes) for k in keys)
    js='''function show(){var h=location.hash.slice(1)||document.querySelector('.entry').id.slice(2);document.querySelectorAll('.entry').forEach(function(e){e.hidden=e.id!=='e-'+h});window.scrollTo(0,0)}
function toggleOv(){var on=!document.body.classList.contains('ov');document.body.classList.toggle('ov',on);try{localStorage.setItem('ov',on?'1':'')}catch(e){}sync()}
function sync(){var on=document.body.classList.contains('ov');document.querySelectorAll('.ovbtn').forEach(function(b){b.setAttribute('aria-pressed',on);b.querySelector('.st').textContent=on?'On':'Off'})}
try{if(localStorage.getItem('ov'))document.body.classList.add('ov')}catch(e){}
addEventListener('hashchange',show);show();sync();'''
    open(out,'w').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Pokédex entry example</title><style>{CSS}</style></head><body><main><p class="mut">Example entries (Pokéwilds v0.11 data, Gen 3 Overhaul on)</p><p>{" · ".join(f"<a href=#{k}>{name(k)}</a>" for k in nav)}</p>{body}</main><script>{js}</script></body></html>')

