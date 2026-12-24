import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
__GEN_FILE__=os.path.join(os.path.dirname(os.path.abspath(__file__)),'gen.py')
exec(open(__GEN_FILE__,encoding='utf-8').read().split("CSS='''")[0])
import habitat as HB
ALIAS={'araichu':'raichu_alolan','aexeggutor':'exeggutor_alolan','amarowak':'marowak_alolan','gdarumaka':'darumaka_galarian','gyamask':'yamask_galarian'}
ROUTES={r:[ALIAS.get(x,x) for x in l] for r,l in HB.ROUTES.items() if r!='rock_smash1'}
EVM='ov'
def evs(k): return D[k]['evolutions'] if EVM=='ov' else ORIGE[k]
FISH={'wooded_lake_fishing1','oasis_pond1','sea1','sand_fishing1','river1','ocean1'}
WATER={'beach2_water','mountain1_water1','wooded_lake_water1'}
def has_evo(k): return any(e['species'] in D for e in evs(k))
def allowed(sp,route,is_water):
    he=has_evo(sp); a=not he
    if 'beach' in route: a=he
    if 'ruins' in route or 'graveyard' in route: a=True
    if route in ['beach2','beach2_rocks','beach2_plateau','savanna2','volcano1','wooded_lake1']: a=True
    if route=='beach2_water': a=is_water
    if route=='mountain1_water1': a=is_water
    if route=='wooded_lake_water1': a=is_water
    elif 'mountain' in route: a=(not he or sp in ['machoke','rhydon','onix'])
    if 'snow' in route: a=(not he or sp in ['sneasel','piloswine'])
    return a
def descendants(k):
    out={};st=[(k,0,[])]
    while st:
        x,n,path=st.pop()
        if n>=4: continue
        for e in evs(x):
            t=e['species']
            if t in D and t!=k and t not in out:
                out[t]=(x,False); st.append((t,n+1,path))
    return out
def method(r):
    if r in FISH: return 'Fishing'
    if r in WATER: return 'Surfing'
    if r=='rock_smash1': return 'Smash rocks'
    return 'Grass / overworld'
def compute():
  ENC={}
  def add(sp,**kw):
    L=ENC.setdefault(sp,[])
    if kw not in L: L.append(kw)
  for r,lst in ROUTES.items():
    if not r: continue
    area=HB.disp(r) or r
    for s in dict.fromkeys(lst):
        if s not in D: continue
        add(s,area=area,route=r,method=method(r),via=None)
        if r in FISH or r=='rock_smash1': continue
        for d,_ in descendants(s).items():
            if allowed(d,r,r in WATER) and frontpath(d):
                add(d,area=area,route=r,method=method(r),via=s)
  for s in HB.GOOD+HB.SUPER:
    if s in D: add(s,area='Fishing',route='rod',method='Good Rod' if s in HB.GOOD else 'Super Rod',via=None)
  return ENC
EVM='base'; BASE=compute(); EVM='ov'; ENC=compute()
for k,L in ENC.items():
    for e in L: e['ov']= e not in BASE.get(k,[]) if 'ov' not in e else e['ov']
RARE={'articuno':'Snow','moltres':'Volcano','zapdos':'Oasis','entei':'Mountain','suicune':'Snow','raikou':'Oasis','arceus':'Anywhere','celebi':'Deep Forest','mew':'Deep Forest'}
for k,a in RARE.items():
    odds='10,000' if k in('arceus','mew') else '12,500'
    where='anywhere outside' if k=='arceus' else 'in this biome'
    after=('Only one at a time, and more can appear even after you catch one.' if k=='mew' else
           'Only one at a time. Once you catch it, it never appears again in that world; if you run or knock it out, it can appear again.')
    ENC.setdefault(k,[]).append(dict(area=a,route='rare',method=f'Rare spawn (lvl 70). Every step you take {where} has a 1 in {odds} chance of it appearing 3 to 8 tiles away (steps while flying don\'t count). {after}',via=None,ov=False))
PAGE={'savanna1':'Savanna','savanna2':'Savanna clearing','beach1':'Sandy grass on islands','beach2':'Beach','beach2_rocks':'Beach rocks','beach2_plateau':'Beach plateau','beach2_water':'Beach shallows','mountain1':'Mountain','mountain1_water1':'Mountain lake','forest1':'Forest','deep_forest':'Deep Forest','wooded_lake1':'Wooded Lake','wooded_lake_water1':'Wooded Lake water','wooded_lake_fishing1':'Wooded Lake','desert1':'Desert','sand_pit1':'Desert sand pit','sand_fishing1':'Desert sand','oasis1':'Oasis','oasis_pond1':'Oasis pond','ruins1_outer':'Ruins (outside)','ruins1_inner':'Ruins (inside)','snow1':'Snow','graveyard1':'Graveyard','volcano1':'Volcano','pkmnmansion1':'Pokémon Mansion','sea1':'Sea','ocean1':'Ocean','river1':'Rivers and other water','rock_smash1':'Smash rocks','ghost':'Deep Forest, Graveyard or Wooded Lake'}
GHOSTS=["litwick","lampent","chandelure","mimikyu","misdreavus","sableye","gastly","haunter","gengar"]
for g in GHOSTS:
    for a in ('Deep Forest','Graveyard','Wooded Lake'):
        ENC.setdefault(g,[]).append(dict(area=a,route='ghost',method='Night ghost ambush when you have no light. The ghost is level 21. Without the Silph Scope it shows up as an unknown GHOST and cannot be caught',via=None,ov=False,time='Night only'))
ENC.setdefault('gengar',[]).append(dict(area='Graveyard',route='gengar',method='Sleeping in a house you built in the Graveyard (lvl 30)',via=None,ov=False,time='While sleeping'))
ENC.setdefault('cacturne',[]).append(dict(area='Desert',route='cacturne',method='Near cacti at night with no light (lvl 32–35)',via=None,ov=False,time='Night only'))
for g in ["gastly","misdreavus","duskull","shuppet"]:
    if g in D: ENC.setdefault(g,[]).append(dict(area='Smashed graves',route='grave',method='Smashing a grave you built (1 in 9 chance, lvl 22)',via=None,ov=False,time='Any time'))
AREA_LV={'beach1':(3,3),'beach2':(12,12),'beach2_rocks':(22,22),'beach2_plateau':(22,22),'beach2_water':(22,22),'deep_forest':(33,33),'desert1':(40,40),'graveyard1':(22,22),'mountain1_water1':(30,30),'oasis1':(22,30),'ruins1_outer':(25,25),'ruins1_inner':(22,22),'sand_pit1':(44,44),'savanna2':(22,22),'volcano1':(22,22),'wooded_lake1':(40,40),'wooded_lake_water1':(30,30),'pkmnmansion1':(30,40),'snow1':(4,44),'mountain1':(4,33),'forest1':(4,40),'savanna1':(4,30)}
def gate(src,dst):
    best=None;st=[(src,1,3)]
    while st:
        x,i,g=st.pop()
        if i>4: continue
        for e in D[x]['evolutions']:
            t=e['species']
            if t not in D or t==x: continue
            p=str(e['parameter']); gg=max(g,int(p)-10*i+3) if p.lstrip('-').isdigit() else g
            if t==dst: best=gg if best is None else min(best,gg)
            else: st.append((t,i+1,gg))
    return best or 0
def gate_world(src,dst):
    best=None;st=[(src,1,-99)]
    while st:
        x,i,g=st.pop()
        if i>4: continue
        for e in D[x]['evolutions']:
            t=e['species']
            if t not in D or t==x: continue
            p=str(e['parameter']); gg=max(g,int(p)-10*i) if p.lstrip('-').isdigit() else g
            if t==dst: best=gg if best is None else min(best,gg)
            else: st.append((t,i+1,gg))
    return best if best is not None else -99
def world_note(e,k):
    if not e.get('via') or e['route'] not in AREA_LV: return ''
    lo,hi=AREA_LV[e['route']]; need=gate_world(e['via'],k)-2
    if hi<need: return 'It is never there when the world is first created.'
    if lo>=need: return 'It can already be there when the world is first created.'
    return 'It can already be there when the world is first created, in the higher-level parts of the area.'
def party_need(e,k):
    if not e.get('via') or e['route'] not in AREA_LV: return None
    lo,hi=AREA_LV[e['route']]; g=gate(e['via'],k)
    a,b=max(lo+4,g),max(hi+4,g)
    return (a,b)
TREE=['pineco','aipom','kakuna','metapod','spinarak','heracross','ledyba','hoothoot','zubat','pidgey','spearow','forretress','applin']
WF=[]
def wf(species,area,page,how,lv):
    for s in species:
        if s in D: WF.append((s,dict(area=area,route='wf',page=page,method=f'{how} (lvl {lv})',via=None,ov=False,time='Any time')))
wf(TREE,'Deep Forest','Deep Forest large trees','Headbutt a tree','20–23')
wf(TREE,'Wooded Lake','Wooded Lake trees','Headbutt a tree','20–23')
wf(TREE,'Mountain','Mountain trees','Headbutt a tree','20–23')
wf(['slugma','geodude','shuckle'],'Mountain','Mountain rocks','Smash a rock','22–24')
wf(['slugma','geodude'],'Volcano','Volcano rocks','Smash a rock','varies')
wf(['shellder','krabby','staryu','dwebble'],'Beach','Island beach rocks','Smash a rock','11–13')
wf(['shellder','krabby','staryu','dwebble'],'Oasis','Oasis rocks','Smash a rock','22')
wf(['exeggutor_alolan'],'Oasis','Oasis palm trees','Headbutt a palm tree','22')
wf(['exeggcute','exeggutor'],'Beach','Island palm trees','Headbutt a palm tree','10–13')
for a in ['Beach','Forest','Savanna','Graveyard','Snow','Wooded Lake']:
    wf(['sudowoodo'],a,a+' berry trees','A full berry tree turns out to be Sudowoodo','20–23')
wf(['trevenant'],'Graveyard','Graveyard trees','Headbutt a tree','30–33')
wf(['phantump'],'Graveyard','Graveyard trees','Headbutt a tree','10–13')
wf(['snover'],'Snow','Snow trees','Headbutt a tree','20–23')
wf(['maractus'],'Desert','Desert cacti','Headbutt a cactus','22')
wf(['milotic'],'Oasis','Oasis pond','One sits at each oasis from the start','44')
wf(['darmanitan_zenmode'],'Ruins','Ruins (outside)','Placed among the ruins from the start; it does not move','35')
wf(['dusclops'],'Ruins','Ruins (inside, lower floors)','Placed on the lower floors from the start; aggressive','44')
for s in ['nidoqueen','nidoking','charizard','venusaur','meganium','nidorina','nidorino']:
    wf([s],'Deep Forest','Deep Forest (near the island center)','A mated pair placed when the world is created','up to 50')
wf(['unown'],'Beach','Cursed trainer-tips sign','Read the cursed sign, then walking encounters become Unown','varies')
for s,e in WF:
    if e not in ENC.setdefault(s,[]): ENC[s].append(e)
def page_area(e):
    if e.get('page'): return e['page']
    return PAGE.get(e['route']) or e['area']
def areas(k):
    out=[]
    for e in ENC.get(k,[]):
        if e['area'] not in out: out.append(e['area'])
    return out
if __name__=='__main__':
    miss=[s for l in ROUTES.values() for s in l if s not in D]; print('route names not in DB:',sorted(set(miss)))
    for k in ['venusaur','ivysaur','suicune','mew','raichu','machamp','machoke','exeggutor_alolan','geodude','golem']:
        print(k,[(e['area'],e['via'],e['ov']) for e in ENC.get(k,[])])
    print('species with any encounter:',len(ENC),'of',len(D))
