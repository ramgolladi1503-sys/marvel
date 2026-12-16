# Stark workshop study · w1-s2

Private, provisional spatial study for the companion observation “Pepper replaces Tony’s chest device.” It imports the existing workshop-sculpt GLB unchanged and adds editable set dressing, a more detailed abstract display prop, a locator, lighting and a three-second camera move. The prop is illustrative and has no functional specification.

## Files

- `stark-workshop-editable.blend` contains separate editable additions, the imported legacy scene, lights and camera animation.
- `stark-workshop-detailed.glb` contains a flattened identity-transform mesh for the constrained WebGL viewer, with embedded PNG PBR textures. It excludes the camera and lights.
- `brushed-alloy-*.png` are original tileable texture sources.
- `cycles-frame-{01,48,72}.png` are actual Cycles CPU renders at 800 × 534, 24 samples. They are study frames, not browser captures.
- `qa-glb.json` and `qa-blender.json` record structural and camera checks. The browser evidence is maintained by the separate viewer.
- `build.py`, `render.py`, `verify_blend.py` and `verify_glb.py` are the reproducible sources. `update_camera.py` records the camera correction applied to the saved blend. The current build source already includes that correction.

## Rebuild and validate

Run from the production root with Blender 5.3.1 on the PATH.

```sh
blender -b -t 4 --python-exit-code 1 -P spatial/stark-workshop/build.py
blender -b spatial/stark-workshop/stark-workshop-editable.blend -t 4 --python-exit-code 1 -P spatial/stark-workshop/verify_blend.py
python3 spatial/stark-workshop/verify_glb.py
for frame in 1 48 72; do
  blender -b spatial/stark-workshop/stark-workshop-editable.blend -t 4 --python-exit-code 1 -P spatial/stark-workshop/render.py -- "$frame"
done
python3 spatial/stark-workshop/verify_glb.py
```

The GLB uses glTF Y-up study metres. Its device locator is approximately `[-0.45, 1.315, 4.12]`. The Blender equivalent is `[-0.45, -4.12, 1.315]`. Frames 1–72 at 24 fps move toward the locator. The camera and lighting remain in the blend file and are not in the flattened GLB.

## Limitations

The inherited people are static, non-likeness figures. Their proportions, hair, hands and intersections need substantial sculpt and pose work. The event staging and workshop identity need full-size source review. The render is a blocking and material study, below the cinematic visual gate. The original source and prior models remain untouched. Rights, independent review and founder approval remain open.
