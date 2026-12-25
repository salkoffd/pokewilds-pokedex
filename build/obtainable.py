"""Which Pokémon can actually be obtained in each mode.

A Pokémon counts as obtainable if you can encounter it (wild, rare spawn, event, fossil,
world feature), evolve it from an obtainable Pokémon with an evolution the game supports,
or hatch it from an egg laid by an obtainable Pokémon (eggs hatch into the base form).
"""
import re

# Pokémon that come from world features (headbutt trees, rocks, berry trees, mated pairs,
# the Unown sign and so on) rather than the route tables.
WORLD = ['pineco','aipom','kakuna','metapod','spinarak','heracross','ledyba','hoothoot','zubat','pidgey',
         'spearow','forretress','applin','slugma','geodude','shuckle','shellder','krabby','staryu','dwebble',
         'exeggutor_alolan','exeggcute','exeggutor','sudowoodo','trevenant','phantump','snover','maractus',
         'milotic','darmanitan_zenmode','dusclops','nidoqueen','nidoking','charizard','venusaur','meganium',
         'nidorina','nidorino','tauros','miltank','unown','banette','mimikyu']
TWO_GENDERS = ('GENDER_F12_5', 'GENDER_F25', 'GENDER_F50', 'GENDER_F75')
OK = {'EVOLVE_LEVEL','EVOLVE_HAPPINESS','EVOLVE_HASINPARTY','EVOLVE_MOVE','EVOLVE_ITEM','EVOLVE_TRADEITEM'}

def compute(G, ov, DD, keys):
    D = G['D']; MOVES = G['MOVES']; P = G['P']
    items = {n.replace(' ', '').replace('_', '') for n in
             re.findall(r'"([A-Z][A-Z0-9 \'\.\-]+)"', open(P + 'scripts/item_data.gd', encoding='utf-8').read())}
    norm = lambda x: str(x).upper().replace(' ', '').replace('_', '')
    why = {}
    for k in keys:
        if any(ov or not e['ov'] for e in DD.ENC.get(k, [])): why[k] = 'found'
    for k in keys:
        for n in G['notes_for'](k):
            if n.startswith('Revive from'): why.setdefault(k, 'fossil')
            elif 'event' in n.lower() or 'battle' in n.lower(): why.setdefault(k, 'event')
    for k in WORLD:
        if k in D: why.setdefault(k, 'world')
    changed = True
    while changed:
        changed = False
        for k in list(why):
            d = D[k]
            for e in (d['evolutions'] if ov else G['ORIGE'][k]):
                t, m, p = e['species'], e['method'], e['parameter']
                if t not in D or t in why or m not in OK: continue
                if m in ('EVOLVE_ITEM', 'EVOLVE_TRADEITEM'): ok = norm(p) in items
                elif m == 'EVOLVE_MOVE': ok = any(norm(l['move']) == norm(p) for l in d['learnset'] if l['move'] in MOVES)
                elif m == 'EVOLVE_HASINPARTY': ok = str(p).lower().replace(' ', '_') in why
                else: ok = True
                if ok: why[t] = 'evolve'; changed = True
            if 'EGG_NONE' not in d.get('egg_groups', []) and (d.get('gender_ratio') in TWO_GENDERS or 'ditto' in why):
                for b in d.get('base_forms', []):
                    s = b['species']
                    if s in D and s not in why: why[s] = 'egg'; changed = True
    return why
