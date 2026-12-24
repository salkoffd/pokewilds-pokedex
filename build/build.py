"""Build the Pokéwilds Pokédex (index.html) from a Pokewilds-Godot checkout.

Usage:
    python build.py /path/to/Pokewilds-Godot/project
or set POKEWILDS_GAME to that folder and run `python build.py`.
"""
import os, sys, runpy, subprocess
# The game files are UTF-8; make sure Python reads them that way on Windows too.
if not sys.flags.utf8_mode:
    sys.exit(subprocess.call([sys.executable, '-X', 'utf8'] + sys.argv))
here = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) > 1:
    os.environ['POKEWILDS_GAME'] = sys.argv[1]
sys.path.insert(0, here)
print('Reading game data and building every page (takes a few minutes)...')
runpy.run_path(os.path.join(here, 'build_modes.py'), run_name='__main__')
print('Assembling the page...')
runpy.run_path(os.path.join(here, 'assemble.py'), run_name='__main__')
