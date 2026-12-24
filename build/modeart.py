import json,os
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from paths import GAME as P, HERE, CACHE
D0=json.load(open(P+'data/pokemon_db.json'))['species']
import megas as _MG; D0.update(_MG.load(D0))
def setup(G):
    RES=G['RES'];ES=G['ES'];D=G['D']
    ex=lambda p: bool(p) and os.path.exists(P+p.replace('res://',''))
    G3F={'arceus','regigigas','regieleki','regidrago'};G3O=G3F|{'raikou','entei','suicune'}
    MEGA={"mega_gengar","mega_charizard_x","mega_charizard_y","mega_blastoise","mega_venusaur","mega_gyarados","mega_kangaskhan","mega_sharpedo"}
    def vf(k):
        if k=='mew': return 'res://assets/original_pokemon/mew/front.png'
        p=(D0.get(k) or {}).get('front')
        if ex(p): return p
        e=ES.get(k,{}).get('normal')
        if ex(e): return e
        if k=='unown': return vf('unown_a')
    def vo(k):
        if k=='unown': return vo('unown_a')
        if k in MEGA and ex(f'res://assets/divinakra_megas/{k}-overworld.png'): return f'res://assets/divinakra_megas/{k}-overworld.png'
        p=(D0.get(k) or {}).get('overworld')
        if ex(p): return p
        if k=='exeggutor_alolan': return 'res://assets/original_pokemon/exeggutor_alolan/overworld.png'
    def of(k):
        if k in G3F: return f'res://assets/gen3_legendaries/{k}-front-normal.png',False
        p=(D.get(k) or {}).get('front')
        if k=='mew': p='res://assets/original_pokemon/mew/front.png'
        if p in RES: return p,False
        e=ES.get(k,{}).get('normal')
        if e in RES: return e,False
        v=vf(k); return (v,True) if v else (None,False)
    SAMEOW={'beheeyem','budew','electivire','hitmontop','ho_oh','petilil'}
    def oo(k):
        if k=='unown': return oo('unown_a')
        if k in G3O: return f'res://assets/gen3_legendaries/{k}-overworld-normal.png',False
        p=(D.get(k) or {}).get('overworld')
        if p in RES: return p,(k in SAMEOW)
        if k=='exeggutor_alolan':
            q='res://assets/original_pokemon/exeggutor_alolan/overworld.png'
            if q in RES: return q,False
        v=vo(k)
        if k in MEGA:
            v=(D0.get(k) or {}).get('overworld')
            return (v,False) if ex(v) else (None,False)
        return (v,True) if v else (None,False)
    return vf,vo,of,oo
