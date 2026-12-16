# Award venue study

Private interpretive study for w1-s1, a companion observation in the Iron Man (2008 film) source contract. The source identifies a casino and an award acceptance. The precise venue, award design and staging have not been verified. No people, flags, logos or dialogue are depicted.

## Files

- build.py creates the editable Blender master, exports the identity-transform GLB and renders Cycles frames 1, 86 and 132.
- make_textures.py generates original tiled color and normal PNGs. The master and GLB embed the maps.
- camera-rail.json records the 5.5-second, 24 fps camera movement.
- validate.py checks the GLB and PNGs and writes validation.json.
- The original set_venue GLB is pinned by hash as historical input. This study replaces its geometry.
- The shorter timing trial is preserved in the handoff root checkpoints/spatial-award-venue-timing-trial-20261216/.

## Reproduce

From the production directory, generate textures with `python3 spatial/award-venue/make_textures.py` using NumPy, Pillow and SciPy. Run `blender -b -t 4 --python-exit-code 1 -P spatial/award-venue/build.py`, then `python3 spatial/award-venue/validate.py` and `python3 previs/award-venue-pilot/prepare.py`. Rebuilding overwrites generated outputs and may change the GLB hash. Review changes and preserve the current checkpoint before rebuilding.

## Review

Serve the production directory on loopback with `python3 -m http.server 8000 --bind 127.0.0.1` and open `http://127.0.0.1:8000/previs/award-venue-pilot/`. Browser tests require Playwright and Chrome as specified in test_browser.py. The local viewer uses a marker to reveal the source observation and permits explicit navigation to the separately gated w1-s2 study.

Visual approval and franchise rights remain unverified. The modeled venue is an interpretive Art Deco ballroom. It does not establish the exact film location or award appearance.
