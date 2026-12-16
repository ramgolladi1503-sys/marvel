# Roadside diner study

Private interpretive architecture for source observation w4-s3, “Thor smashes a cup,” source cue Diner, Bible page 14. The cutaway includes a static ceramic consequence on the counter. The character, motion and exact filmed set are unverified and unmodeled. This is an architectural proposal, with no founder or rights approval.

## Reproduction

From the production root, generate original PBR maps with `python3 spatial/roadside-diner/make_textures.py` (NumPy, Pillow, SciPy). Run `blender -b -t 4 --python-exit-code 1 -P spatial/roadside-diner/build.py`, then `python3 spatial/roadside-diner/validate.py` and `python3 previs/roadside-diner-pilot/prepare.py`. Rebuilding overwrites generated files and may change hashes. Checkpoint existing outputs first.

Serve locally with `python3 -m http.server 8000 --bind 127.0.0.1` and open `http://127.0.0.1:8000/previs/roadside-diner-pilot/`. The browser test uses Playwright and local Chrome. Run `../.venv/bin/python previs/roadside-diner-pilot/test_browser.py` to validate consent, geometry, camera movement, inspection, slate and return, keyboard, reduced motion and mobile fit. The scene links to an unavailable w4-s4 slate. Source and visual approval remain pending.
