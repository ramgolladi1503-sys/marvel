# Spatial review

The review hub links private geometric studies to their source contracts, editable models, GLBs, camera blocking and real browser captures. These are interpretive studies awaiting founder approval. A passing browser report verifies only its stated checks.

## Run locally

From the production directory, run

```sh
python3 spatial/build_spatial_index.py --check
python3 -m http.server 8765 --bind 127.0.0.1
```

Open http://127.0.0.1:8765/spatial/index.html . Select each study to reveal details, then open its viewer. WebGL 2 is required for the interactive viewers. Local HTTP is required for asset loading and SHA-256 verification.

## Update

Run `python3 spatial/build_spatial_index.py` after deliberately updating a study and its browser evidence. Review the manifest diff before accepting it. The script checks source and asset hashes, capture hashes, browser PASS reports and source event IDs. It records hashes for editable models, camera rails and Cycles frames as well. It stops on mismatches. `--check` also detects manifest drift without writing.

The manifest is generated from pinned pilot contracts. The viewer source holds Stark's executable camera blocking. Asgard, New York and Wakanda use separate Blender Z-up rails, converted to glTF Y-up in their viewers. New York covers the skyline and tower locator. Wakanda covers exterior context. Their missing narrative staging is listed in the hub. Each study has its own consent gate. The hub's reveal is a presentation control, not access control for local files.

## Validation and rollout

1. Run each pilot's `test_browser.py` with its Playwright environment after any geometry or viewer change.
2. Rebuild the manifest and run `--check`.
3. Review the actual captures, source continuity, scene staging, camera and interaction with the founder.
4. Keep production promotion disabled until the applicable visual, rights and technical reviews are recorded.

No automatic approval or deployment is performed. A source link and passing framebuffer test do not establish visual fidelity, finished character staging, collision-free motion or rights clearance.
