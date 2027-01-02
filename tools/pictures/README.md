# Pictures of the website

Two scripts use the finished website, run `python tools/languages.py` before them:

```
python share.py                  # the link preview site/img/share.jpg, from the home page
python tiles.py                  # tiles of the blog articles in site/img/tiles
```

The rest are the 3D pictures, used in the README and in some articles. Trains, tracks and scenes are built in Blender from code. All models are our own designs. Do not add real sets, minifigures or logos.

```
pip install bpy opencv-python-headless pillow playwright fonttools brotli scikit-image
python boxart.py hero .5 14      # preview of the main picture; 1 36 is the final quality
python boxart.py passenger 1 30  # station; also front, side1, side2, sidetrack, sidescene
python parts.py p-hub 1 28       # p-hub, p-motor, p-medium, p-light
python screens.py                # screenshots of the app for the phone and for the README
python act.py phone 1 40
python together.py                # phones that play together, for the home page
python bigshapes.py               # moulded shapes of the big-brick train for bigtrain.py, once
python bigbricks.py big-train 1 60  # big bricks and the remote control; also big-track, big-loco, remote, p-remote
python export_big.py              # finishes these pictures and saves them to site/img
python mixed.py                  # the phone next to the remote control
python export.py                 # finishes the pictures and saves them to site/img
python counting.py 28 1 48       # charts of the blog article about the counter; also 29, 30, bricks, then export
python layers.py                 # train, track and trees of the playable part
python cards.py                  # README banner; its share picture is replaced by share.py
python logo.py figtree-latin-900-normal.woff2
```

Look: models completely sharp, surroundings soft and muted, long lens, the train runs diagonally towards you. No glows and no oversaturated colors.

The scripts need these files, which are not part of the repository:

- `assets/`: photos of surroundings from [Poly Haven](https://polyhaven.com/hdris) (CC0), names are in `real.py` and `boxart.py`
- `figtree800.ttf`: the font Figtree ExtraBold, for the numbers on the trains
- `figtree-latin-900-normal.woff2`: from the npm package `@fontsource/figtree`, for the logo
