# Wakanda exterior study

Private pre-production study for source event w18-1 in R15_scene_contracts.json, Bible page 28. The geometry is an interpretation of the valley context. It does not establish canonical architecture or depict the coronation, the actors, the ritual or the next scene.

## Deliverables

- `build.py` imports the pinned authored valley terrain, removes its original buildings and vegetation, and adds a new cutaway, ribbed towers, pedestrian bridges, trees and a camera rail.
- `wakanda-exterior.blend` retains editable objects, packed textures, lights and animated camera.
- `wakanda-exterior.glb` is the baked, identity-transform geometry for the browser viewer.
- `camera-rail.json` records the Blender framing and coordinate conversion.
- `cycles-01.png`, `cycles-36.png` and `cycles-72.png` are actual Cycles renders.
- `validate.py` checks GLB structure, transforms, geometry and PNG existence and writes `validation.json`.
- Earlier rejected visual trials are preserved outside production in `checkpoints/spatial-wakanda-rejected-20261216/` at the handoff root. The checkpoint includes a SHA-256 inventory. Exclude these trials from review.

## Reproduce

From the production directory, with Blender 5.3 available as `blender` run

```sh
blender -b -t 4 --python-exit-code 1 -P spatial/wakanda-exterior/build.py
python3 spatial/wakanda-exterior/validate.py
python3 previs/wakanda-exterior-pilot/prepare.py
```

The build overwrites the current generated outputs. Preserve a checkpoint before rebuilding. Export bytes can vary with Blender version, so review the new hash before updating the pinned study. The script intentionally checks both input hashes.

## Browser

From the production directory, run `python3 -m http.server 8000 --bind 127.0.0.1` and open `http://127.0.0.1:8000/previs/wakanda-exterior-pilot/`. The local browser test requires Playwright and Chrome at the path specified in its script. Run `python3 previs/wakanda-exterior-pilot/test_browser.py` in that environment.

## Limits

Visual approval remains pending. The trees have overly dark shadows and the shoulder has visible faceting. The browser uses a perspective approximation of the Blender orthographic framing. The next-scene button opens an unavailable production slate and supports return. Source permission is a local review gate and does not establish franchise rights. No external assets were published.
