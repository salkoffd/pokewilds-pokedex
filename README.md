# Pokéwilds Pokédex

A searchable Pokédex for [Pokéwilds Godot](https://github.com/TryTheSauceBoss/Pokewilds-Godot) v0.11, built from the game's own code and data files.

**[Open the Pokédex](https://salkoffd.github.io/pokewilds-pokedex/)**

## What's in it

- Every Pokémon in the game, with its battle and overworld sprites, whether you can obtain it, where to find it, field skills and notes.
- A page for each Pokémon: stats, type defenses, evolution chart, encounter locations, harvest items, level-up moves, overworld behavior and breeding.
- A page for each move: type, category, power, accuracy, PP, the game's description, and every Pokémon that learns it by level.
- A **Vanilla / Gen3 Overhaul** button that switches the whole Pokédex between the base game and the Gen 3 Overhaul mod (the GEN3 OVERHAUL option in the game's settings).
- Flags for game bugs, such as battle sprites that show the wrong Pokémon.

Everything was read from the game files, not tested in-game, so treat it as a guide. If you find a mistake, please open an issue.

## Use it offline

Download `index.html` and open it in any browser. It's one self-contained file (about 14 MB) with all the sprites inside it, so it works with no internet connection.

## Build it yourself

The `build` folder has the Python scripts that make `index.html` from the game's files. They read the species data, route tables, Gen 3 Overhaul mod and art straight from a copy of the game's source code.

1. Install [Python](https://www.python.org/downloads/) 3.10 or newer.
2. Install Pillow, the image library the scripts use: `pip install -r build/requirements.txt`
3. Get the game's source code: download [Pokewilds-Godot](https://github.com/TryTheSauceBoss/Pokewilds-Godot) (Code → Download ZIP) and unzip it. These scripts were written for v0.11.
4. Run the build, pointing it at the game's `project` folder (the one that contains `data`, `scripts` and `assets`):

   ```
   python build/build.py path/to/Pokewilds-Godot/project
   ```

It takes about a minute and writes a new `index.html` next to the `build` folder. A newer version of the game may need changes to the scripts.

### What each script does

| File | What it does |
| --- | --- |
| `build.py` | Runs the whole build. |
| `paths.py` | Finds the game folder and the build's cache folder. |
| `gen.py` | Reads the game data and writes one Pokémon's page: stats, type defenses, evolution chart, encounters, harvest, moves, behavior and breeding. |
| `build_modes.py` | Runs `gen.py` twice, once as vanilla and once with the Gen 3 Overhaul patched in, keeps both versions wherever they differ, and builds the list rows. |
| `data2.py` | Works out where each Pokémon can be encountered, from the route tables and the game's spawn rules. |
| `habitat.py` | Reads the route tables and fishing lists. |
| `modeart.py` | Picks the battle and overworld art the game shows in each mode. |
| `megas.py` | Adds the wild Megas and the Mega Gengar boss. |
| `obtainable.py` | Works out which Pokémon you can actually get in each mode (found, event, fossil, evolving or hatching). |
| `movepages.py` | Builds the move pages, with descriptions made the same way as the game's `move_details.gd`. |
| `assemble.py` | Puts everything into the single `index.html` page. |
| `notes.json` | A few hand-checked notes (fossils, events) shown on some pages. |

## Bugs found in the game

While building this, I found a number of bugs in Pokéwilds Godot and the Gen 3 Overhaul. They're listed in [BUGS.md](BUGS.md).

## Credits

- **Game data and code:** Pokéwilds Godot by TryTheSauceBoss and contributors, a port of SheerSt's PokéWilds.
- **Overworld art:** the PokéWilds community artists, as credited in the game.
- **Gen 3 Overhaul art and data:** BansheeStudio's Pokémon Wilds Gen 3 Overhaul.
- **Mega overworld art:** Divinakra and the community Mega art included in the game.

This is a free, non-commercial fan project and is not affiliated with Nintendo, Game Freak, Creatures or The Pokémon Company. Pokémon and Pokémon character names are trademarks of Nintendo.
