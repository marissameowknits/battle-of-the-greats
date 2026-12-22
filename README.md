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
| `ui.gd` | Menus, health bars, captions, touch pad, keyboard and controller |
| `fighter3.gd` | Fighter bodies and movement |
| `arena.gd` | Sky, light and haze for each stage |
| `fx.gd`, `snd.gd` | Projectiles, sparks and sound |
| `data/game.json` | Fighters, quotes, poses, moves and unlock rules |
| `fighters/`, `skins/`, `faces/` | Fighter models, skin and portraits |
| `stages/`, `fxm/`, `shaders/` | Stages, projectile models and materials |
| `tools/` | Scripts that made these files from the web version. Their folder paths need changing before they run on another computer |

## Make the apps

Use Project, then Export. Windows and Android are already set up. Android also needs the Android SDK, Java and your own signing key, set in Editor Settings.

The human models started from MakeHuman (CC0). The fonts use the SIL Open Font License, in `fonts/LICENSE.txt`.

## Adventure

Adventure mode walks through 18 places in six chapters. You fight the Unfinished, find memory pages, meet the greats, and face the Curator. The story and its dialogue are invented. The facts on the memory pages are real.

- `adv.gd` runs the adventure.
- `data/adventure.json` holds every place, line, choice and ending, so the story can be edited without touching the code. `tools/people/make.py` writes that file.

## Movement

Punches, kicks, sword cuts, falls, getting up, walking and running come from recordings of real people in the [CMU Graphics Lab Motion Capture Database](http://mocap.cs.cmu.edu), which is free for all uses. It was created with funding from NSF EIA-0196217. `tools/motion/clips.py` cuts the recordings into `data/moves.bin`.
