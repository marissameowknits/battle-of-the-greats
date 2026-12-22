# Clash of Centuries

A 3D fighting game that runs in the browser. Twenty-four people from history, from Cleopatra to Eisenhower, face off in twelve arenas, each with their own moves, supers and famous quotes.

![Blackbeard against Joan of Arc on a pirate ship](img/hero.jpg)

## Play it on your computer

The game loads its own files, so it needs a small local web server. Double-clicking `index.html` will not work.

```bash
git clone https://github.com/marissameowknits/clash-of-centuries.git
cd clash-of-centuries
python3 -m http.server 8000
```

Then open http://localhost:8000. There is no build step.

## Controls

| Action | Phone | Player 1 | Player 2 |
| --- | --- | --- | --- |
| Move, jump, crouch | Left pad | WASD | Arrows |
| Punch, Kick, Block | Buttons | F, G, H | K, L, J |
| Special, Super | Buttons | R, T | O, P |

In solo matches the arrows also move player 1.

## What is inside

- **Characters:** human models with adjustable anatomy, fitted costumes, hair made of strands, and bones posed by code
- **Movement:** every joint is a spring, feet stay planted and step on their own, and faces blink, track the rival and react
- **Rendering:** physically based materials, shadows, reflections, bloom and color grading in WebGL 2 through three.js
- **Arenas:** built from code when they load, including the textures
- **Game rules:** a fixed 60-step-per-second loop, combos, blocking, a computer opponent with three difficulty levels, and an arcade ladder
- **Cloth:** skirts, coats and capes are simulated, so they swing, trail and drape over the legs
- **Statue room:** finish a rival with your Special and their statue goes on show. 3 times turns it bronze, 5 turns it gold. Progress is saved in the browser
- **Graphics menu:** auto, high or light. High adds floor reflections, contact shadows, background blur and sharper skin, and is the default on computers
- **Phones:** touch controls, and picture quality that drops by itself on slower devices

| Path | What it holds |
| --- | --- |
| `index.html` | Home page and game screen |
| `a/game.js` | Rules, controls, computer opponent, camera |
| `a/engine.js` | Materials, fighter bones, final picture |
| `a/stage.js` | The twelve arenas |
| `a/fx.js` | Projectiles, sparks and lightning |
| `a/roster.js` | Fighters, moves, quotes and sources |
| `tools/` | Python scripts that build the fighters |

## Credits

- Human base mesh and shape data from [MakeHuman](https://github.com/makehumancommunity/makehuman) and [MPFB](https://github.com/makehumancommunity/mpfb2), both CC0 for assets
- [three.js](https://threejs.org), MIT license
- Built with Claude

Quotes list their source in the game. Lines marked "attributed" have no confirmed original source. The faces are artistic interpretations. The dictators are here as opponents to beat, and their win screens state what they did.
