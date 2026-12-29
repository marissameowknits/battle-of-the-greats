# Battle of the Greats

A torn-paper adventure that runs in the browser. The Narrator tore everyone out of history. You travel through his book with Harriet Tubman, find the pieces of each name, fight to free that person, and walk them home.

![Harriet Tubman leads five freed fighters down a night road](img/road.jpg)

**Play now:** https://marissameowknits.github.io/battle-of-the-greats/

## The game

It opens with a short film about the Narrator. The adventure has five chapters, each with its own map: Sand and marble, Snow and sails, Iron and thunder, Paint and lightning, and The last pages. On every page you jump ink pools, climb ledges, ride drifting pages, dodge lightning, fight ink creatures and find four scraps of a name. The whole name opens the fight to free that person, and then you can play as them. Harriet leads everyone down the road home along the way, and rides Alexander’s horse through a storm. You can start again from any chapter you have reached.

There are twenty fighters, each with their own stage, power and full power, and the Narrator at the end. Thirteen of them unlock when you free them. During a fight he writes lines in ink, and three hits cross a line out before it comes true. One fight mode lets you pick both fighters.

The lines shown before a fight are real sayings with their sources, except the words the Narrator has changed. It plays with touch, keyboard or gamepad.

## What is where

- `index.html` and `home.js`: the home page
- `play/`: the game. `adventure.js` has the maps and pages, `game.js` the fights, `sound.js` the sound
- `paper/`: sends the old link to the game

## Play it on your computer

The game loads its own files, so it needs a small local web server. Double-clicking `index.html` will not work.

```bash
git clone --depth 1 https://github.com/marissameowknits/battle-of-the-greats.git
cd battle-of-the-greats
python3 -m http.server 8000
```

Then open http://localhost:8000.

The 3D game is a separate game with its own story: [battle-of-the-greats-3d](https://github.com/marissameowknits/battle-of-the-greats-3d).
