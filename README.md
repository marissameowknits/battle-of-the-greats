# Battle of the Greats, Godot version

The PC and Android version of [Battle of the Greats](https://marissameowknits.github.io/battle-of-the-greats/), built in Godot 4.8. The web version is on the `main` branch.

## Open it

1. Get Godot 4.8 (the standard version, not .NET).
2. Download this branch, or run `git clone -b godot --single-branch https://github.com/marissameowknits/battle-of-the-greats.git`
3. Import `project.godot` in Godot. The first start takes a few minutes while Godot imports the pictures and sounds.
4. Press F5 to play.

## Where things are

| File | What it does |
| --- | --- |
| `game.gd` | Rules, moves, computer opponent, unlocks and camera |
| `adv.gd`, `stops.gd` | The adventure: map, rides, races, sea battles, night watch, bosses, smith and rivals |
| `ui.gd` | Menus, health bars, captions, touch pad, keyboard and controller |
| `fighter3.gd` | Fighter bodies and movement |
| `arena.gd` | Sky, light and haze for each stage |
| `fx.gd`, `snd.gd` | Projectiles, sparks and sound |
| `data/game.json` | Fighters, quotes, poses, moves and unlock rules |
| `fighters/`, `skins/`, `faces/` | Fighter models, skin and portraits |
| `stages/`, `fxm/`, `shaders/` | Stages, projectile models and materials |
| `pats/` | Painted cloth for 14 fighters: tartan, lace, florals, gold thread |
| `tools/` | Scripts that made these files from the web version. Their folder paths need changing before they run on another computer |

## Make the apps

Use Project, then Export. Windows and Android are already set up. Android also needs the Android SDK, Java and your own signing key, set in Editor Settings.

The human models started from MakeHuman (CC0). The fonts use the SIL Open Font License, in `fonts/LICENSE.txt`.

## Cloth and light

The clothing prints and the soft light on the stages were made with scripts and [Blender](https://www.blender.org).

- `tools/blender/pats.py` and `parts.py` paint the cloth and rebuild parts of the armor.
- `tools/blender/bake_all.py` works out shade, bounced sun and torch glow for each stage. The result is saved in the stage's corner colors, so it costs nothing while playing.

## Hair

Every head carries one hanging chain, worked out each step in `strands()` in `fighter3.gd`. `shaders/hair.gdshader` moves each strand by how loosely it hangs, so a ponytail swings and a short cut keeps its shape.

## Camera shots, counters and outfits

- `shot3()` and `film()` in `game.gd` move the camera for entrances, Supers, knockouts and wins. Players can turn this off in Settings.
- A block raised within 9 steps (0.15 seconds) of a hit is a counter. See `hurt()`.
- `paint_fit()` picks each fighter's second colors, and `cloth.gdshader` recolors the cloth.
- `data/mouth.json` says where each mouth is, so `fighter3.gd` can place the teeth.

## Adventure

The Curator throws you into the past, and you walk home through seven eras on a map of the world. There are 82 stops: fights, rides, escapes, vaults, riddles and markets. The story and its dialogue are invented. The facts on the memory pages are real.

- `adv.gd` runs the adventure and draws the map.
- `data/journey.json` holds every era, stop, weapon, line and ending. A new era only needs new entries there. `tools/journey/journey.py` writes that file, and `map.py` draws the map from Natural Earth coastlines.

## Supers

Every Super uses sculpted models with their movement baked into a small picture, one row per frame, so a legion of 15 soldiers costs little.

- `tools/supers/` sculpts the animals, soldiers, ships and trains in Python and saves them as `.sup` files. `msup.gd` turns those into scenes in `fxm/`.
- `shaders/sup.gdshader` moves them. `fx.gd` places them and draws smoke, fire, water and debris.

## Movement

Punches, kicks, sword cuts, falls, getting up, walking and running come from recordings of real people in the [CMU Graphics Lab Motion Capture Database](http://mocap.cs.cmu.edu), which is free for all uses. It was created with funding from NSF EIA-0196217. `tools/motion/clips.py` cuts the recordings into `data/moves.bin`.
