# How zbarbezat.com is made

The street and the rooms are 3D scenes built in Blender. The camera moves are filmed in those scenes, and the page plays them.

- `concepts/`  the page. The words are in `rooms.html`; `build_d26.py` puts the page together as `d26.html`.
- `blender/`   the houses, the rooms and the color grade.
- `street/`    the tree, the passing cars, the night versions.
- `flight/`    the camera moves: `render.sh` and `finish.sh` for street to room, `links.sh` and `links_finish.sh` for room to room.
- `publish.py` copies the finished page into the website repo, and these files into its `source/` folder.

## Change the words

    cd concepts
    # edit rooms.html
    python3 build_d26.py
    cd ..
    python3 publish.py

Then commit and push `main`. This works from `source/` in the website repo, which is where the page is edited. Running `publish.py` from the older `~/src/site-redesign` folder would write over it.

## Not included

The 3D models, textures, scene files and reference photos aren't here, so the scenes can't be rendered from this folder alone. Credits for the models are on the site.
