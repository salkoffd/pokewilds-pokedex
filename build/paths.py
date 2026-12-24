"""Where the game files are, and where the build writes its output.

Set POKEWILDS_GAME to the "project" folder of a Pokewilds-Godot checkout
(the folder that holds data/, scripts/ and assets/), or pass it to build.py.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.environ.get('POKEWILDS_GAME', '')
if not GAME or not os.path.isfile(os.path.join(GAME, 'data', 'pokemon_db.json')):
    sys.exit('Set POKEWILDS_GAME to the Pokewilds-Godot "project" folder (the one with data/pokemon_db.json).')
GAME = os.path.abspath(GAME) + os.sep
CACHE = os.path.join(HERE, 'cache')
os.makedirs(CACHE, exist_ok=True)
