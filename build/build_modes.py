import re,json,html,sys,os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from paths import CACHE
SRC=open(os.path.join(HERE,'gen.py'),encoding='utf-8').read().replace("if __name__=='__main__':","if False:")
NEW_EVO='''
def evo_html(k,hashes):
    rebuild('ov' if not VAN else 'base'); FIRST.clear(); t=tree(root(k),k,hashes,set()); rebuild('base')
    xn='<p class="note">✕ = this evolution never happens in the game. The game only evolves Pokémon by level, friendship, items, knowing a move, or having a certain Pokémon in the party; trade, time-of-day level, stat-based and location evolutions (and misspelled items) never trigger.</p>' if '✕' in t else ''
    return f'<div class="evo">{t}</div>{xn}'
'''
def load(van):
    s=SRC
    if van:
        s=s.replace("for k,v in M.items():\n    if k in D: D[k].update(v)","pass")
    s=s.replace("MODE='base'","MODE='base'\nVAN=%s"%van)
    # where(): vanilla skips overhaul-only rows, no cross-mode notes
    s=s.replace("    for e in es:\n        if e['route']=='ghost':","    for e in es:\n        if VAN and e['ov']: continue\n        if e['route']=='ghost':",1)
    s=s.replace("    if rows and allov: t='<p class=\"note vonly\">No wild encounters without the Gen3 Overhaul.</p>'+t.replace('<table class=\"wt\">','<table class=\"wt ovonly\">',1)\n","")
    G={'__name__':'gen','__GEN_FILE__':os.path.join(HERE,'gen.py')}; exec(s,G)
    exec(NEW_EVO,G)
    if van:
        G['RES'].clear() if False else None
        G['RES']={}
        G['G3L_FRONT'].clear(); G['G3L_OW'].clear()
        MEGA={"mega_gengar","mega_charizard_x","mega_charizard_y","mega_blastoise","mega_venusaur","mega_gyarados","mega_kangaskhan","mega_sharpedo"}
        old_ow=G['owpath']
        def owpath(k,old_ow=old_ow):
            p=f'res://assets/divinakra_megas/{k}-overworld.png'
            if k in MEGA and os.path.exists(G['P']+p[6:]): return p
            return old_ow(k)
        G['owpath']=owpath
    else:
        RES=G['RES']; G3F=G['G3L_FRONT']; G3O=G['G3L_OW']
        pic0,ow0=G['pic'],G['ow']
        pic=pic0
        def ow(k,ow0=ow0):
            h=ow0(k); p=G['owpath'](k)
            if p and (p not in RES or k in {'beheeyem','budew','electivire','hitmontop','ho_oh','petilil'}) and k not in G3O and not k.startswith('mega_') and '<img' in h: h=h+'<small class="g2">Vanilla</small>'
            return h
        G['pic']=pic; G['ow']=ow
    return G
GV=load(True); GO=load(False)
import data2 as DD
MEGA_ENC={
 'mega_venusaur':('Forest','Forest','Wild Mega, one per world. It wanders near the spot where it first appeared'),
 'mega_charizard_x':('Volcano','Volcano','Wild Mega, one per world: Mega Charizard X or Y, picked at random. Catch it and the other one appears'),
 'mega_charizard_y':('Volcano','Volcano','Wild Mega, one per world: Mega Charizard X or Y, picked at random. Catch it and the other one appears'),
 'mega_blastoise':('Beach','Tidal beach','Wild Mega, one per world. It wanders near the spot where it first appeared'),
 'mega_gyarados':('Water','Any water (not tidal)','Wild Mega, one per world. It swims near the spot where it first appeared'),
 'mega_sharpedo':('Water','Any water (not tidal)','Wild Mega, one per world. It swims near the spot where it first appeared'),
 'mega_kangaskhan':('Desert','Desert','Wild Mega, one per world. It wanders near the spot where it first appeared'),
 'mega_gengar':('Forest','Forest nearest your start','Boss battle, one per world. It waits in the forest closest to where your world starts (at least 8 tiles from the start point)'),
}
for _k,(_a,_p,_m) in MEGA_ENC.items():
    DD.ENC.setdefault(_k,[]).append(dict(area=_a,route='wf',page=_p,method=f'{_m} (lvl 70)',via=None,ov=False,time='Any time'))
MEGA_SHORT={k:('Boss battle, once per world' if k=='mega_gengar' else 'Wild Mega, once per world') for k in MEGA_ENC}
FIX={'ho_oh':'Ho-Oh','mrmime_galarian':'Mr. Mime Galarian','farfetch_d':"Farfetch'd",'farfetch_d_galarian':"Farfetch'd Galarian",'sirfetch_d':"Sirfetch'd",'jangmo-o':'Jangmo-o','hakamo-o':'Hakamo-o','kommo-o':'Kommo-o','mrmime':'Mr. Mime','mime_jr':'Mime Jr.','nidoran_m':'Nidoran♂','nidoran_f':'Nidoran♀','mrrime':'Mr. Rime','porygon_z':'Porygon-Z','hooh':'Ho-Oh','farfetchd':"Farfetch'd",'sirfetchd':"Sirfetch'd",'type_null':'Type: Null','jangmo_o':'Jangmo-o','hakamo_o':'Hakamo-o','kommo_o':'Kommo-o'}
def nice(k):
    if k in FIX: return FIX[k]
    D=GO['D']
    if k not in D: return k.replace('_',' ').title()
    return D[k]['name'].replace('_',' ').title().replace('Flabebe','Flabébé')
for G in (GV,GO):
    G['name']=nice; G['D']['sliggoo']['dex']=705; G['D']['ursaluna']['dex']=901
D=GO['D']; DV=GV['D']
KEYS=[k for k in D if not k.startswith('unown_')]
REGIONAL=('_alolan','_galarian','_hisuian')
def _reg(k):
    for r in REGIONAL:
        if r in k: return r
    return None
def _sortkey(k):
    """Pokédex order, but each regional line comes right after its normal line:
    Growlithe, Arcanine, Growlithe Hisuian, Arcanine Hisuian. Megas follow their base form."""
    r=_reg(k)
    if not r: return (D[k]['dex'],0,1 if k.startswith('mega_') else 0,k)
    base=k.replace(r,'',1); anchor=k; stage=0
    while True:
        nxt=[e['species']+r for e in GV['D'].get(anchor.replace(r,'',1),{}).get('evolutions',[]) if e['species']+r in D]
        if not nxt: break
        anchor=nxt[0]; stage+=1
    end=base; seen=set()
    while end not in seen:
        seen.add(end); ev=GV['D'].get(end,{}).get('evolutions',[])
        if not ev or ev[0]['species'] not in D: break
        end=ev[0]['species']
    return (max(D[anchor]['dex'],D[end]['dex'] if end in D else 0),1,-stage,k)
KEYS.sort(key=_sortkey)
hashes=set(KEYS)
import hashlib,collections
def shared_map(G,van):
    R=G['RES']; H=collections.defaultdict(list); P_={}
    for k in KEYS:
        p=G['frontpath'](k)
        if not p: continue
        try: b=G['Z'].read(R[p]) if (p in R) else open(G['P']+p[6:],'rb').read()
        except Exception: continue
        from PIL import Image as _I; import io as _io
        im=_I.open(_io.BytesIO(b)).convert('RGBA'); w,h=im.size
        if h>w: im=im.crop((0,0,w,w))
        H[hashlib.md5(im.tobytes()).hexdigest()].append(k); P_[k]=p
    out={}
    for ks in H.values():
        if len(ks)>1:
            for k in ks: out[k]=[x for x in ks if x!=k]
    return out,P_
SHV,PV=shared_map(GV,True); SHO,PO=shared_map(GO,False)
def broken_set(G):
    # battle sprites whose file is squashed into a thin vertical strip (the game shows them like that too)
    from PIL import Image as _I; import io as _io
    out=set()
    for k in KEYS:
        p=G['frontpath'](k)
        if not p: continue
        try: b=G['Z'].read(G['RES'][p]) if p in G['RES'] else open(G['P']+p[6:],'rb').read()
        except Exception: continue
        im=_I.open(_io.BytesIO(b)).convert('RGBA'); w,h=im.size
        if h>w: im=im.crop((0,0,w,w))
        bb=im.getbbox()
        if bb and (bb[2]-bb[0])*3<(bb[3]-bb[1]): out.add(k)
    return out
BRV=broken_set(GV); BRO=broken_set(GO)
print('broken art: vanilla',sorted(BRV),'overhaul',sorted(BRO))
BROKEN_NOTE='<p class="note wnote"><b>Battle sprite bug:</b> the game\'s picture for this Pokémon is squashed into a thin strip, so it shows up broken in battle.</p>'
print('shared art: vanilla',len(SHV),'overhaul',len(SHO))
OWNERS={'goomy','growlithe','ursaring','slaking','dedenne','swoobat','vanillite','komala','decidueye','fomantis','eldegoss'}
# Near-copies the exact-match check can't see: Growlithe Hisuian's battle sprite is Growlithe's
# with a few pixels changed (checked by comparing every battle sprite).
for _d in (SHV,SHO): _d['growlithe_hisuian']=['growlithe']
OWNER_OF={}
for _k,_o in SHV.items():
    _g=[_k]+_o; _w=[x for x in _g if x in OWNERS]
    OWNER_OF[_k]=_w[0] if _w else 'shellos'
for _d in (SHV,SHO):
    for _k in list(_d):
        if _k in OWNERS: del _d[_k]
def oname(k):
    o=OWNER_OF.get(k,'')
    return 'Shellos' if o=='shellos' else nice(o)
def wrong_note(k,SH):
    if k not in SH: return ''
    o=OWNER_OF.get(k); who='Shellos' if o=='shellos' else f'<a href="#{o}">{html.escape(nice(o))}</a>'
    sh=' (Shellos has sprite files but no species data in the game.)' if o=='shellos' else ''
    others=[x for x in SH[k] if x!=o and x not in OWNERS]
    tail=f' The same picture is also used for {", ".join(f"<a href=\"#{x}\">{html.escape(nice(x))}</a>" for x in others)}.' if others else ''
    return f'<p class="note wnote"><b>Battle sprite bug:</b> the game shows {who}’s picture here, not {html.escape(nice(k))}.{sh}{tail}</p>'
def split(h):
    parts=re.split(r'(?=<h2>)',h); return parts
def combine(hv,ho):
    pv,po=split(hv),split(ho)
    if len(pv)!=len(po): return f'<div class="md-v">{hv}</div><div class="md-o">{ho}</div>'
    out=''
    for a,b in zip(pv,po):
        out+=a if a==b else f'<div class="md-v">{a}</div><div class="md-o">{b}</div>'
    return out
import obtainable
OBV=obtainable.compute(GV,False,DD,KEYS); OBO=obtainable.compute(GO,True,DD,KEYS)
print('obtainable: vanilla',len(OBV),'overhaul',len(OBO))
NOTAV='<p>Not currently available in this game version.</p>'
def unavail(h,ok):
    if ok: return h
    return re.sub(r'(<h2>Where to find</h2>).*?(?=<h2>)',lambda m:m.group(1)+NOTAV,h,count=1,flags=re.S)
ENT={}; ndiff=0
for k in KEYS:
    hv=unavail(GV['entry'](k,hashes),k in OBV); ho=unavail(GO['entry'](k,hashes),k in OBO)
    hv=hv.replace('<h2>Field skills</h2>',wrong_note(k,SHV)+(BROKEN_NOTE if k in BRV else '')+'<h2>Field skills</h2>',1); ho=ho.replace('<h2>Field skills</h2>',wrong_note(k,SHO)+(BROKEN_NOTE if k in BRO else '')+'<h2>Field skills</h2>',1)
    if k=='ursaluna':
        hv=hv.replace('<tr><th>National №</th><td>901</td>','<tr><th>National №</th><td>901 <small class="mutd">(the game data lists it as 217, Ursaring\'s number, a bug)</small></td>'); ho=ho.replace('<tr><th>National №</th><td>901</td>','<tr><th>National №</th><td>901 <small class="mutd">(the game data lists it as 217, Ursaring\'s number, a bug)</small></td>')
    if k=='sliggoo': ho=ho.replace('<tr><th>National №</th><td>705</td>','<tr><th>National №</th><td>705 <small class="mutd">(the Gen 3 Overhaul data lists it as 704, a bug)</small></td>')
    # strip section wrapper so combine works inside
    st=f'<section class="entry" id="e-{k}">'
    hv=hv.replace(st,'',1).rsplit('</section>',1)[0]; ho=ho.replace(st,'',1).rsplit('</section>',1)[0]
    ENT[k]=st+combine(hv,ho)+'</section>'; ndiff+= hv!=ho
print('entries',len(ENT),'differ',ndiff)
# ---------------- list rows
import modeart
vf,vo,of,oo=modeart.setup(GO)
def pic(path,kind,van):
    if not path: return None,None
    R=GO['RES']
    if van: GO['RES']={}
    try: u=GO['img'](path,'front' if kind=='f' else 'over',0 if kind=='f' else 4)
    finally: GO['RES']=R
    return u,GO['LAST']
def cell(path,kind,fb=False,van=False):
    u,sz=pic(path,kind,van or fb); cls='bs' if kind=='f' else 'os'
    if not u: return f'<span class="miss {cls}m">missing art</span>'
    sc=min(2.5,80/max(sz)) if kind=='o' else 1
    st=f' style="width:{sz[0]*sc:.0f}px;height:{sz[1]*sc:.0f}px"' if kind=='o' else ''
    tag='<small class="g2">Vanilla</small>' if fb and kind=='o' else ''
    if kind=='f' and path in BROKENP: tag='<small class="wart" title="The game\'s file is squashed into a thin strip">Broken art</small>'
    if kind=='f' and path in SHARED: tag='<small class="wart" title="'+html.escape(SHARED[path])+'">Wrong art</small>'
    return f'<span class="lart"><img class="{cls}" src="{u}" alt=""{st} loading="lazy">'+tag+'</span>'
SHARED={}; BROKENP=set()
def artcell(k,kind):
    global SHARED,BROKENP
    v=vf(k) if kind=='f' else vo(k)
    o,fb=(of if kind=='f' else oo)(k)
    BROKENP={v} if k in BRV else set()
    SHARED={v:'This is '+oname(k)+'\'s picture'} if k in SHV else {}
    a=cell(v,kind,van=True)
    BROKENP={o} if k in BRO else set()
    SHARED={o:'This is '+oname(k)+'\'s picture'} if k in SHO else {}
    b=cell(o,kind,fb); SHARED={}; BROKENP=set()
    return f'<div>{a}</div>' if a==b else f'<div><span class="m-v">{a}</span><span class="m-o">{b}</span></div>'
def dual(a,b): return a if a==b else f'<span class="m-v">{a}</span><span class="m-o">{b}</span>'
def habchips(k):
    A=DD.areas(k); o=''; anyv=False
    for a in A:
        es=[e for e in DD.ENC[k] if e['area']==a]
        ov=all(e['ov'] for e in es); up=all(e['via'] for e in es); anyv|=not ov
        tip=[]
        if up: tip.append('Only appears as an evolved wild '+' / '.join(sorted({nice(e['via']) for e in es}))+' when your party outlevels the area')
        if ov: tip.append('Only in the Gen3 Overhaul')
        o+=f'<span class="chip{" ovc" if ov else ""}"'+(f' title="{html.escape(". ".join(tip))}"' if tip else '')+f'>{html.escape(a)}{"<b class=up>▲</b>" if up else ""}</span>'
    if not A: return '<span class="none">—</span>'
    if not anyv: o+='<span class="none vdash">—</span>'
    return o
def notes(k):
    out=[n for n in GO['notes_for'](k) if not n.startswith('Rare legendary')]
    if k in MEGA_SHORT: out=[MEGA_SHORT[k]]
    SHORT={'volcarona':'Event battle in the Ruins (lvl 60)','spiritomb':'Odd Keystone event in a Graveyard (lvl 25)'}
    if k in SHORT: out=[SHORT[k]]
    if any(e['route']=='rare' for e in DD.ENC.get(k,[])): out.append('Rare spawn until you catch it' if k!='mew' else 'Rare spawn, can appear again after you catch one')
    if k=='ursaluna': out.append('Game data lists it as #217 (bug)')
    return out
def fsk(G,k): return ''.join(f'<span class="chip" title="{G["FM_DESC"][m]}">{m}</span>' for m in G['field_skills'](k)) or '<span class="none">—</span>'
OBMARK='<span class="ob" title="Obtainable">✓</span>'; NOMARK='<span class="none" title="Not obtainable">—</span>'
rows=[]
for k in KEYS:
    tv='/'.join(t.title() for t in DV[k]['types']); to='/'.join(t.title() for t in D[k]['types'])
    hv='|'.join(a for a in DD.areas(k) if any(not e['ov'] for e in DD.ENC[k] if e['area']==a)); ho='|'.join(DD.areas(k))
    rows.append((KEYS.index(k),f'''<a class="row" href="#{k}" data-n="{html.escape(nice(k).lower())} {D[k]['dex']}" data-tv="{' '.join(DV[k]['types'])}" data-to="{' '.join(D[k]['types'])}" data-hv="{hv}" data-ho="{ho}" data-fv="{' '.join(GV['field_skills'](k))}" data-fo="{' '.join(GO['field_skills'](k))}" data-obv="{'1' if k in OBV else ''}" data-obo="{'1' if k in OBO else ''}"><div class="num">{D[k]['dex']}</div>{artcell(k,'f')}{artcell(k,'o')}<div class="nm">{html.escape(nice(k))}<small>{dual(html.escape(tv),html.escape(to))}</small></div><div class="obc">{dual(OBMARK if k in OBV else NOMARK, OBMARK if k in OBO else NOMARK)}</div><div class="chips">{habchips(k)}</div><div class="chips">{dual(fsk(GV,k),fsk(GO,k))}</div><div class="note">{'<br>'.join(map(html.escape,notes(k))) or '<span class="none">—</span>'}</div></a>'''))
def ph(dex,nm,f=None,o=None,note=''):
    a=cell(f,'f',van=True) if f else cell(None,'f'); b=cell(o,'o',van=True) if o else cell(None,'o')
    _pos=next((i for i,kk in enumerate(KEYS) if D[kk]['dex']>dex and not _reg(kk)),len(KEYS))-0.5
    return (_pos,f'''<div class="row placeholder" data-n="{nm.lower()} {dex}" data-tv="" data-to="" data-hv="" data-ho="" data-fv="" data-fo="" data-obv="" data-obo=""><div class="num">{dex}</div><div>{a}</div><div>{b}</div><div class="nm">{nm}<small>Not in v0.11 data</small></div><div class="obc none">—</div><div class="none">—</div><div class="none">—</div><div class="note none">{note}</div></div>''')
SHARED={'res://assets/original_pokemon/shellos_east/front.png':"This is Goomy's picture"}
rows.append(ph(422,'Shellos','res://assets/original_pokemon/shellos_east/front.png','res://assets/original_pokemon/shellos_east/overworld.png','No species data. Its battle art file is a copy of Goomy\'s; its overworld art is real but not linked to any species.'))
SHARED={}
rows.append(ph(772,'Type: Null',note='No species data or art.'))
rows.append(ph(899,'Wyrdeer',note='No species data or art.'))
rows.sort(key=lambda r:r[0])
LIST=''.join(r[1] for r in rows)
IMG={}
def ded(s):
    def rep(m):
        u=m.group(1)
        if u not in IMG: IMG[u]=len(IMG)
        return f'data-i="{IMG[u]}"'
    return re.sub(r'src="(data:image/png;base64,[A-Za-z0-9+/=]+)"',rep,s)
import movepages
from paths import GAME as _GAME
MPAGES,MNAMES,MORDER=movepages.build(GV,GO,KEYS,nice,_GAME)
ENT.update(MPAGES)
LIST=ded(LIST); ENT={k:ded(v) for k,v in ENT.items()}
IMGS=[None]*len(IMG)
for u,i in IMG.items(): IMGS[i]=u[len('data:image/png;base64,'):]
TYPES=['NORMAL','FIRE','WATER','ELECTRIC','GRASS','ICE','FIGHTING','POISON','GROUND','FLYING','PSYCHIC','BUG','ROCK','GHOST','DRAGON','DARK','STEEL','FAIRY']
AREAS=['Forest','Deep Forest','Savanna','Beach','Mountain','Snow','Wooded Lake','Desert','Oasis','Ruins','Graveyard','Volcano','Pokémon Mansion','Ocean','River','Water','Fishing','Smashed graves','Anywhere']
used=set(a for k in KEYS for a in DD.areas(k)); AREAS=[a for a in AREAS if a in used]+sorted(used-set(AREAS))
FMS=[m for m in GO['FM_ORDER'] if any(m in GO['field_skills'](k) or m in GV['field_skills'](k) for k in KEYS)]
json.dump({'LIST':LIST,'ENT':ENT,'IMGS':IMGS,'ORDER':KEYS,'AREAS':AREAS,'FMS':FMS,'TYPES':TYPES,'NAMES':{**{k:nice(k) for k in KEYS},**MNAMES},'MORDER':['move-'+m.lower() for m in MORDER],'CSS':GO['CSS']},open(os.path.join(CACHE,'built.json'),'w'))
print('rows',len(rows),'imgs',len(IMGS))
