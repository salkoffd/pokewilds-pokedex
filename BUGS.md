# Bugs found while building the Pokédex (Pokéwilds Godot v0.11)
1. Graveyard grass (`grass_graveyard1`) never triggers random encounters (missing from `SourceWorldData.is_grass()`). Already reported.
2. Pikachu replaced by a lower-level Rattata after a catch. Cause not found.
3. #422 Shellos, #772 Type: Null, #899 Wyrdeer have no species data (Shellos has unused art).
4. "Gmrmime" entry: Mr. Mime's number and stats, Goomy's battle art, no overworld art, empty learnset.
5. Gen 3 Overhaul misspelled stones: "Tunderstone" (Ditto → Magnemite), "Mooon Stone" (Onix → Snubbull).
6. Species harvest data is never used (Timburr Log, Gurdurr Scrap Metal, Conkeldurr Concrete, ...).
7. Empty or tiny learnsets: Rotom's five forms (none), Latias (Teleport only), Gmrmime (none).
8. Cleanup: 441 learnset moves aren't implemented and are dropped at startup (Florges is left with one move).
9. Observation: TM/HM data exists for 931 species but nothing uses it.
10. Observation: egg-move data exists for 358 species, but inheritance needs a same-species partner that knows the move.
11. Gen 3 Overhaul: Meganium gender ratio "GENDER_F12.5" (should be GENDER_F12_5), so Meganium is treated as genderless and can't breed with another Meganium.
12. POWER lights the area like FLASH but doesn't protect from night ghosts (`_flash_is_active()` only checks FLASH).
13. Gen 3 Overhaul: Sliggoo's dex number is set to 704 (same as Goomy); should be 705.
14. Gen 3 Overhaul: 51 species have growth rate "0, 0, 0, 0" (or "0, 0"); the game falls back to a 1,000,000-exp curve (e.g. Pikachu, Meganium).
15. Observation: "Medium Fast" uses the same exp curve as "Fast" (800,000 to level 100); in the main series it's 1,000,000.
16. 25 evolution rules can never trigger: the game only evolves by level, friendship, item, known move or party member. Trade, day/night level, Atk/Def comparison, location, beauty, held-item-at-time and similar rules (e.g. Tyrogue → Hitmonlee/Hitmonchan/Hitmontop) never fire.
17. Cleanup: the `rock_smash1` encounter table (Geodude, Geodude, Shuckle) is never used; smashable rocks get their Pokémon from the world generator instead.
18. Gen 3 Overhaul typos in types: Metagross is "STEEL", "STEEL type" and Golduck is "WATER", "psychic". The game doesn't recognize either second type, so it does nothing: Metagross plays as pure Steel and Golduck as pure Water (no Psychic weaknesses, resistances or same-type bonus). Metagross should be Steel/Psychic. The overhaul also makes Beldum and Metang pure Steel (base data: Steel/Psychic); if that wasn't intended, the whole line should be Steel/Psychic.
19. Wrong battle sprites: 49 species share just 10 pictures (the same image in both `battle_front_frames/` and `original_pokemon/`). For example, Ursaluna, Bisharp, Pawniard, Rufflet, Samurott and Samurott Hisuian all show Ursaring's sprite; the Deoxys forms, Fennekin, Rookidee, Wynaut, Gmrmime and others show Goomy's (so do Shellos's unused sprite files); Snivy, Servine, Serperior, Lurantis and Staraptor show Slaking's. Growlithe Hisuian also shows Growlithe's sprite, with only a few pixels changed. The Pokédex lists every group (a "Wrong art" tag). Present since the earliest commit available (Oct 11, 2026).
20. Ursaluna's National Dex number is 217 (Ursaring's); it should be 901.
21. The in-game Pokédex is a fixed list of 386 entries (`data/pokedex_roster.json`) that the Gen 3 Overhaul doesn't update, so 113 Pokémon you can catch with the overhaul never register. *(overhaul)*
22. Even without the overhaul, 10 catchable Pokémon are missing from the in-game Pokédex: Bonsly, Happiny, Magby, Mantyke and Smoochum (from eggs), Cacnea, Skorupi, Shuppet, and the regular Darumaka and Darmanitan (only the Galarian and Zen forms are listed).
23. Electivire is in the in-game Pokédex but can't be obtained without the overhaul, because Electabuzz never appears.
24. 300 overhaul learnsets list the same move at several levels (Nidorino: Earthquake at 25, 40 and 52; Poison Jab at 22, 37 and 49). Wild Pokémon take their last four moves (`moves_for_level` in `pokemon_ecology.gd`, then `make_pokemon`) without removing repeats, so a level 52+ wild Nidorino knows Poison Jab, Earthquake, Poison Jab, Earthquake. At level 50, 27 overhaul species get a repeated move (1 in vanilla). Your own Pokémon skip moves they already know (`_learn_level_moves`). Nidoking's overhaul learnset is also out of order: Ice Punch is listed at level 36 between levels 43 and 49, almost certainly a typo for 46 (no other learnset, vanilla or overhaul, is out of order). *(overhaul)*
25. Broken battle sprites: Arcanine Hisuian, Bonsly, Perrserker, Tangrowth and Togekiss use files in `evolution_supplement/` whose picture is squashed into a thin vertical strip, so they look broken in battle. The game has no other battle art for them.
