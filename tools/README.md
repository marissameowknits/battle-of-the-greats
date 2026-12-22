# Character builder

These Python scripts make the 3D fighters: body shape, clothes, hair, skin textures, bones and baked shading. The finished fighters are already in `../a`, so the game does not need this step.

```bash
pip install numpy scipy trimesh embreex pillow
git clone --depth 1 https://github.com/makehumancommunity/makehuman
git clone --depth 1 https://github.com/makehumancommunity/mpfb2
MAKEHUMAN=makehuman MPFB=mpfb2 python make.py        # every fighter
MAKEHUMAN=makehuman MPFB=mpfb2 python make.py joan   # just one
```

New files land in `out/`. Copy them into `../a`, and update the file sizes in the `SIZE` list at the top of `../a/game.js` so the loading bar stays accurate.

| File | What it does |
| --- | --- |
| `human.py` | Loads the MakeHuman body and its shape controls |
| `kit.py` | Mesh, noise and bone tools |
| `person.py` | Clothing, hair, face paint and shading tools |
| `chars.py`, `chars2.py`, `chars3.py` | One recipe per fighter |
| `make.py` | Builds and saves the files |
