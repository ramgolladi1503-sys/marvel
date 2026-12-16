# Lab interior architectural study

Private architectural cutaway for source observation w2-s5. The source identifies a laboratory and a discovery. The curved room, bare island and closed cabinetry are interpretive. Characters, samples, instruments, procedures and the discovery action are unmodeled. The exact location and continuity remain unverified. The original set_lab GLB is pinned as historical input and its geometry is replaced.

## Deliverables and reproduction

- build.py creates the editable Blender master, exports the identity-transform GLB and renders Cycles frames 1, 71 and 108.
- make_textures.py generates original tiled color and normal PNGs. Maps are packed into the master and GLB.
- camera-rail.json records the 4.5-second, 24 fps camera movement.
- validate.py checks the GLB and PNGs and writes validation.json.
- The earlier architectural trial is preserved at the handoff root under checkpoints/lab-architecture-first-trial-20261216/.

From the production directory run `python3 spatial/lab-interior/make_textures.py` with NumPy, Pillow and SciPy. Run `blender -b -t 4 --python-exit-code 1 -P spatial/lab-interior/build.py`, then `python3 spatial/lab-interior/validate.py` and `python3 previs/lab-interior-pilot/prepare.py`. Rebuilding overwrites generated outputs and may change the GLB hash. Preserve a checkpoint and review changes before rebuilding.

## Review

Serve the production directory on loopback with `python3 -m http.server 8000 --bind 127.0.0.1` and open `http://127.0.0.1:8000/previs/lab-interior-pilot/`. The browser test requires Playwright and Chrome as specified in test_browser.py.

Visual approval and franchise rights remain unverified. The viewer opens an unavailable w2-s6 slate and supports return.
