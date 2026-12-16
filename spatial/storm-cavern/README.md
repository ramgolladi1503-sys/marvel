# Storm cavern study

Private interpretive shelter environment for w2-s4. The source identifies a cave and sheltering from a storm. The cave shape, wet entrance and dry shelf are proposed staging. The exact location and staging remain unverified. Characters and sheltering action are unmodeled. The original set_cavern GLB is pinned as historical input and its geometry is replaced.

## Deliverables and reproduction

- build.py creates the editable Blender master, exports the identity-transform GLB and renders Cycles frames 1, 71 and 108.
- make_textures.py generates original tiled color and normal PNGs. Maps are packed into the master and GLB.
- camera-rail.json records the 4.5-second, 24 fps camera movement.
- validate.py checks the GLB and PNGs and writes validation.json.
- The earlier geometry trial is preserved at the handoff root under checkpoints/spatial-cavern-geometry-trial-20261216/.

From the production directory run `python3 spatial/storm-cavern/make_textures.py` with NumPy, Pillow and SciPy. Run `blender -b -t 4 --python-exit-code 1 -P spatial/storm-cavern/build.py`, then `python3 spatial/storm-cavern/validate.py` and `python3 previs/storm-cavern-pilot/prepare.py`. Rebuilding overwrites generated outputs and may change the GLB hash. Preserve a checkpoint and review changes before rebuilding.

## Review

Serve the production directory on loopback with `python3 -m http.server 8000 --bind 127.0.0.1` and open `http://127.0.0.1:8000/previs/storm-cavern-pilot/`. The browser test requires Playwright and Chrome as specified in test_browser.py.

Visual approval and franchise rights remain unverified. The rock surface and water ripples are stylized. The viewer opens an unavailable w2-s5 slate and supports return.
