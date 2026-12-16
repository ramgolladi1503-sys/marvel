# Private workshop geometry pilot

This viewer loads the SHA-256-pinned `spatial/stark-workshop/stark-workshop-detailed.glb`
only after title consent. It uses the existing native WebGL2 renderer and a
source-linked locator. It is an editable geometry study for observation
`w1-s2` with an explicit cut to blocking for `w1-s3`. It does not claim to
depict the intervention or the next observation's test action in motion.

## Run locally

From the production directory:

```sh
python3 previs/stark-workshop-pilot/prepare_contract.py
python3 -m http.server 8768 --bind 127.0.0.1
```

Open http://127.0.0.1:8768/previs/stark-workshop-pilot/ . Allow the title,
select the projected marker or click visible device geometry, then inspect the
device. Next performs a deliberate cut. Return restores the previous pose.
Drag, scroll, or use the focused canvas arrow and plus/minus keys to explore.
Reduced-motion mode cuts to the final camera pose.

## Verify

```sh
../.venv/bin/python previs/stark-workshop-pilot/test_browser.py
```

The test requires Playwright and Google Chrome at the path in the test file.
It starts a loopback-only server, uses SwiftShader, tests consent, real draw
calls, framebuffer pixels, visible-triangle picking, camera movement,
interaction gates, cut/return, reduced motion and mobile fit. It writes real
browser captures and the result to `evidence/`. The source extractor retains
the source file hash. `asset.json` holds the pinned asset hash, bounds and
locators. Update them only after checking the replacement GLB and rerunning
the test. The renderer expects identity-transformed indexed triangles.

## Limits

The figures and location are interpretive studies. The second observation
uses a different camera pose of the same geometry, with its action still
unmodeled. The marker is an authored locator and pointer picking tests the
nearest actual GLB triangles within the locator's tolerance. The camera path
has not been collision-certified. Source fidelity, visual quality, rights
and founder approval remain open. These captures certify the tested pilot
only, and do not establish full-story coverage.
