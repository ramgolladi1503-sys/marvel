# Apartment interior study

Private interpretive interior for w2-s2. The source identifies an apartment and a breathing observation. The layout, furniture and floor mat are proposed staging. No character or breathing action is modeled. The original set_apartment GLB is pinned as historical input and its geometry is replaced.

## Deliverables

- build.py creates the editable Blender master, exports the identity-transform GLB and renders Cycles frames 1, 71 and 108.
- make_textures.py generates original tiled color and normal PNGs. Textures are packed into the master and GLB.
- camera-rail.json records the 4.5-second, 24 fps camera movement.
- validate.py checks the GLB and PNGs and writes validation.json.
- Earlier visual trials are preserved at the handoff root under checkpoints/spatial-apartment-trial-20261216/ and checkpoints/spatial-apartment-wall-gap-20261216/.

## Reproduce

From the production directory, run `python3 spatial/apartment-breathing/make_textures.py` with NumPy, Pillow and SciPy. Run `blender -b -t 4 --python-exit-code 1 -P spatial/apartment-breathing/build.py`, then `python3 spatial/apartment-breathing/validate.py` and `python3 previs/apartment-breathing-pilot/prepare.py`. Rebuilding overwrites generated outputs and may change the GLB hash. Preserve a checkpoint and review changes before rebuilding.

## Review

Serve the production directory on loopback with `python3 -m http.server 8000 --bind 127.0.0.1` and open `http://127.0.0.1:8000/previs/apartment-breathing-pilot/`. The browser test requires Playwright and Chrome as specified in test_browser.py.

The study remains visibly simplified. The character and action, exact film set, visual approval and franchise rights are unresolved. The viewer opens an unavailable w2-s3 slate and supports return.
