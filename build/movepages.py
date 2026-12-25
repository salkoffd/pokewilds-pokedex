"""Move pages: one page per move, with the description the game shows when a Pokémon
is learning a move (built the same way as scripts/move_details.gd) and the Pokémon
that learn it by level in each mode."""
import re, html

def _effects(game):
    src = open(game + 'scripts/move_details.gd', encoding='utf-8').read()
    return dict(re.findall(r'"([A-Z0-9_]+)":"([^"]*)"', src.split('static func')[0]))

def effect_text(move, MOVES, EFF):
    e = MOVES[move]['effect'].replace('EFFECT_', '', 1)
    if e in EFF: return EFF[e]
    for st in ["SP_ATK", "SP_DEF", "ACCURACY", "EVASION", "ATTACK", "DEFENSE", "SPEED"]:
        if not e.startswith(st + '_'): continue
        part = e[len(st) + 1:]
        nm = {"SP_ATK": "Sp. Atk", "SP_DEF": "Sp. Def"}.get(st, st.capitalize())
        r = ("Raises " if part.startswith("UP") else "Lowers ") + nm
        if part.endswith("_2"): r += " sharply"
        if part.endswith("_HIT"): r = "May " + r.lower().replace("raises ", "raise ").replace("lowers ", "lower ")
        return r + "."
    return "Effect: " + e.replace('_', ' ').capitalize() + "."

def title(key): return key.replace('_', ' ').title()

def learners(G, keys, move):
    out = []
    for k in keys:
        lv = [int(l['level']) for l in G['D'].get(k, {}).get('learnset', []) if l['move'] == move]
        if lv: out.append((k, min(lv)))  # earliest level it learns the move
    return out

def table(G, rows, nice):
    if not rows: return '<p class="note">No Pokémon learns this move by leveling up.</p>'
    body = ''.join(
        f'<tr><td><a class="mlr" href="#{k}">{G["pic"](k, "msp")}<span>{html.escape(nice(k))}</span></a></td>'
        f'<td>{G["D"][k]["dex"]}</td><td>{lv}</td></tr>' for k, lv in rows)
    return f'<p class="note">{len(rows)} Pokémon</p><table class="mlt"><tr><th>Pokémon</th><th>No.</th><th>Level</th></tr>{body}</table>'

def build(GV, GO, keys, nice, game):
    EFF = _effects(game); MOVES = GO['MOVES']; CAT = GO['CAT']
    pages, names = {}, {}
    order = sorted(MOVES, key=title)
    for mv in order:
        m = MOVES[mv]; pw = int(m['power']); cat = 'Status' if pw == 0 else CAT.get(mv, 'SPECIAL').title()
        ch = int(m.get('effect_chance') or 0)
        info = (f'<table class="info"><tr><th>Type</th><td><span class="ty t-{m["type"].lower()}">{m["type"].title()}</span></td></tr>'
                f'<tr><th>Category</th><td><span class="cat c-{cat.lower()}">{cat}</span></td></tr>'
                f'<tr><th>Power</th><td>{pw if pw > 1 else "—"}</td></tr>'
                f'<tr><th>Accuracy</th><td>{str(m["accuracy"]) + "%" if m["accuracy"] else "—"}</td></tr>'
                f'<tr><th>PP</th><td>{m["pp"]}</td></tr>'
                + (f'<tr><th>Effect chance</th><td>{ch}%</td></tr>' if ch else '') + '</table>')
        desc = html.escape(effect_text(mv, MOVES, EFF))
        lv_v, lv_o = learners(GV, keys, mv), learners(GO, keys, mv)
        tv, to = table(GV, lv_v, nice), table(GO, lv_o, nice)
        learn = tv if (tv == to) else f'<div class="md-v">{tv}</div><div class="md-o">{to}</div>'
        key = 'move-' + mv.lower(); names[key] = title(mv)
        pages[key] = (f'<section class="entry move" id="e-{key}"><div class="hero"><div><h1>{title(mv)}</h1>{info}</div></div>'
                      f'<h2>In-Game Description</h2><p class="mdesc">{desc}</p>'
                      f'<h2>Learned by level-up</h2>{learn}</section>')
    return pages, names, order
