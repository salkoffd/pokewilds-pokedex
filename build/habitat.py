import re,json,collections
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from paths import GAME as P, HERE, CACHE
src=open(P+'scripts/source_route_data.gd').read()
body=src[src.index('const ALLOWED_POKEMON'):src.index('const DEFAULT_ALLOWED_POKEMON')]
ROUTES={m.group(1):re.findall(r'"([a-z0-9_]+)"',m.group(2)) for m in re.finditer(r'"([a-z0-9_]*)":\s*\[(.*?)\]',body,re.S)}
def lst(n): 
    m=re.search(n+r'\s*:=\s*\[(.*?)\]',src,re.S); return re.findall(r'"([a-z0-9_]+)"',m.group(1))
GOOD=lst('GOOD_ROD_POKEMON');SUPER=lst('SUPER_ROD_POKEMON');DAY=lst('DAY_POKEMON');NIGHT=lst('NIGHT_POKEMON')
def disp(r):
    for pre,nm in (('mountain','Mountain'),('deep_forest','Deep Forest'),('forest','Forest'),('savanna','Savanna'),('beach','Beach'),('desert','Desert'),('sand_','Desert'),('wooded_lake','Wooded Lake'),('graveyard','Graveyard'),('oasis','Oasis'),('ruins','Ruins'),('snow','Snow'),('volcano','Volcano'),('pkmnmansion','Pokémon Mansion'),('river','River'),('sea','Ocean'),('ocean','Ocean'),('rock_smash','Smash rocks')):
        if r.startswith(pre): return nm
TOK={'FOREST':'Forest','SAVANNA':'Savanna','DEEP_FOREST':'Deep Forest','WOODED_LAKE':'Wooded Lake','MOUNTAIN':'Mountain','MOUNTAIN_WATER':'Mountain','VOLCANO':'Volcano','DESERT':'Desert','BEACH':'Beach','ROCK_SMASH':'Smash rocks','RIVER':'River','OASIS':'Oasis','SNOW':'Snow','GRAVEYARD':'Graveyard','RUINS':'Ruins','TIDAL_BEACH':'Beach','TIDAL_BEACH_PLATEAU':'Beach','TIDAL_BEACH_ROCKS':'Beach','TIDAL_BEACH_WATER':'Beach','PKMNMANSION':'Pokémon Mansion','RUINS_OUTER':'Ruins','RUINS_INNER':'Ruins','WOODED_LAKE_WATER':'Wooded Lake','WOODED_LAKE_FISHING':'Wooded Lake','OCEAN_FISHING':'Ocean','OCEAN':'Ocean','SAND_FISHING':'Desert','SAND_PIT':'Desert','OASIS_POND':'Oasis'}
def habitat(k,spawn):
    out=[]
    for r,l in ROUTES.items():
        if k in l and r:
            n=disp(r)
            if n and n not in out: out.append(n)
    if k in GOOD or k in SUPER:
        if 'Fishing' not in out: out.append('Fishing')
    for t in spawn:
        if t!='TYPE':
            n=TOK.get(t)
            if n and n not in out: out.append(n)
    return out
if __name__=='__main__':
    d=json.load(open(P+'data/pokemon_db.json'))['species']
    print(sorted(set(sum(ROUTES.values(),[])))[:0], len(ROUTES), list(ROUTES))
    unk=collections.Counter(t for v in d.values() for t in v['spawn_biomes'] if t!='TYPE' and t not in TOK); print('unmapped tokens',unk)
    H={k:habitat(k,v['spawn_biomes']) for k,v in d.items()}
    print('omanyte',H['omanyte'],'geodude',H['geodude'],'shuckle',H['shuckle'],'bulbasaur',H['bulbasaur'],'sableye',H['sableye'])
    print('smash rocks:',[k for k,v in H.items() if 'Smash rocks' in v])
    print('empty habitat:',sum(1 for v in H.values() if not v),'of',len(H))
