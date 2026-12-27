# Battle of the Greats

A torn-paper fighting game that runs in the browser. The Narrator controls everyone in history with ink. You free them one fight at a time and walk them home with Harriet Tubman.

![Harriet Tubman leads five freed fighters down a night road](img/road.jpg)

**Play now:** https://marissameowknits.github.io/battle-of-the-greats/

## The game

It opens with a short film about the Narrator. Six fighters each have their own stage, power and full power. He writes lines in ink during each fight, and three hits cross a line out before it comes true. Between story fights you walk the freed fighters down a night road and burn the ink hands that reach up. He is the last fight, and finishing the story unlocks Harriet Tubman.

The lines shown before a fight are real sayings with their sources, except the words the Narrator has changed. It plays with touch, keyboard or gamepad.

## What is where

- `index.html` and `home.js`: the home page
- `play/`: the game, with its drawings, sound and opening film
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
