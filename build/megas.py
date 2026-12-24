import json,copy
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from paths import GAME as P, HERE, CACHE
def load(D):
    """The game merges data/mega_species.json into the species database (pokemon_data.gd),
    and builds Mega Gengar from Gengar plus the boss data in source_event_data.gd."""
    out=json.load(open(P+'data/mega_species.json'))
    # Mega Gengar's overworld sheet is 2x4 frames; lay it out like the other 6-frame sheets.
    from PIL import Image
    mg=os.path.join(CACHE,'mega_gengar_overworld.png')
    if not os.path.exists(mg):
        src=Image.open(P+'assets/community_mega_gengar/princess_phoenix_sheet.png').convert('RGBA')
        o=Image.new('RGBA',(192,32))
        for i,row in enumerate([1,1,3,3,0,0]): o.paste(src.crop(((i%2)*32,row*32,(i%2)*32+32,row*32+32)),(i*32,0))
        o.save(mg)
    g=copy.deepcopy(D['gengar'])
    g.update({'id':'mega_gengar','name':'MEGA GENGAR','stats':[300,65,80,130,170,95],'catch_rate':3,
      'evolutions':[],'base_forms':[{'species':'gastly','weight':100}],'fully_evolved':True,
      'learnset':[{'level':70,'move':m} for m in ('SHADOW_CLAW','NIGHT_SHADE','LICK')],
      'front':'res://assets/community_mega_gengar/battle/front-normal.png',
      'overworld':'res://'+os.path.relpath(mg,P).replace(os.sep,'/'),'mega_base_species':'gengar','mega_habitat':'DEEP FOREST'})
    out['mega_gengar']=g
    return out
