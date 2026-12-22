# Skit studio (Rupee X-Ray)
Animated 3D characters with lip-sync, rendered on CPU with Blender (`pip install bpy scikit-image opencv-python scipy`).

- `mh.py`, `dress.py`, `people.py`: the approved human cast (Papa, Mummy, Pinky, Chhotu, Dadi, Rocky, Lobhi Boss, Vicky, Neha Madam). `people.py <mood> <percent> <names>` draws portraits.
- `cast.py`, `kitten.py`, `anime.py`: Ullu Sir, Tinda, kitten, ghost, chacha. The human Papa/Boss in `cast.py` and Pinky in `actors.py` are the OLD faces: do not use them.
- `actors.py`: sets (home, vault, table), phone prop, tears, old shots.
- `film1/`: "Papa ka phone lock": voices (`v.py`), music (`music.py`), edit (`film.py`, `go.py`).

Setup: clone https://github.com/makehumancommunity/makehuman (assets CC0) to `/home/claude/mh/makehuman`; put this folder at `/home/claude/rupee-xray-cast/studio` and `film1` beside it (paths are hard-coded). Lip-sync needs Rhubarb 1.14.0 in `tools/`.
