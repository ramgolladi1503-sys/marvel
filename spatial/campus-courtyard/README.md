# Campus courtyard study

Private interpretive environment for w2-s3. The source gives a campus and a recognition observation. The courtyard, arcade and bench are proposed staging. Exact location and continuity remain unverified. The characters and recognition action are unmodeled. The original set_school GLB is pinned as historical input and its geometry is replaced.

## Deliverables and reproduction

- build.py creates the editable Blender master, exports the identity-transform GLB and renders Cycles frames 1, 79 and 120.
- make_textures.py generates original tiled color and normal PNGs. Maps are packed into the master and GLB.
- camera-rail.json records the 5-second, 24 fps camera movement.
- validate.py checks the GLB and PNGs and writes validation.json.
- The earlier foliage trial is preserved at the handoff root under checkpoints/spatial-campus-foliage-trial-20261216/.

From the production directory run `python3 spatial/campus-courtyard/make_textures.py` with NumPy, Pillow and SciPy. Run `blender -b -t 4 --python-exit-code 1 -P spatial/campus-courtyard/build.py`, then `python3 spatial/campus-courtyard/validate.py` and `python3 previs/campus-courtyard-pilot/prepare.py`. Rebuilding overwrites generated outputs and may change the GLB hash. Preserve a checkpoint and review changes before rebuilding.

## Review

Serve the production directory on loopback with `python3 -m http.server 8000 --bind 127.0.0.1` and open `http://127.0.0.1:8000/previs/campus-courtyard-pilot/`. The browser test requires Playwright and Chrome as specified in test_browser.py.

Visual approval and franchise rights remain unverified. The architecture and foliage are simplified. The viewer opens an unavailable w2-s4 slate and supports return.
