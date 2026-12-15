# Circular diorama production

All geometry originates in local GLBs. The editable Blender files add a modeled
platform, physical materials, cyan and gold lights, and an orthographic camera.
Cycles renders are studies awaiting source and artistic review. They do not
certify film locations, likenesses, transitions or final website quality.

## Run locally

From the production root, using the supplied virtual environment and Blender:

```sh
../.venv/bin/python diorama/review_legacy.py
../.venv/bin/python diorama/batch.py --threads 2 --webgl --only asgard_arrival_v2
../.venv/bin/python diorama/batch.py --threads 6 --full --webgl --only asgard_arrival_v2
../.venv/bin/python diorama/index.py
../.venv/bin/python diorama/shots.py --threads 2 --only asgard_arrival_v2
../.venv/bin/python -m http.server 8767 --bind 127.0.0.1
```

Open `http://127.0.0.1:8767/docs/preproduction/index.html` for the review book
and `http://127.0.0.1:8767/previs/navigation-review.html` for navigation.
Run browser validation with the server active:

```sh
../.venv/bin/python diorama/capture.py
../.venv/bin/python previs/test_navigation_review.py
../.venv/bin/python diorama/index.py
```

`--only` accepts source IDs or folder names. `--legacy` includes the inherited
manifest and should be combined with an explicit reviewed `--only` list.
`--full` produces 7680×4320 Cycles renders. `--device METAL` requires a
compatible Cycles Metal device. CPU is the default. `shots.py --full` renders
8K overview frames, which can take substantial time and disk space. Source
camera directions are constrained to show the platform. The immersive camera
keys remain separately available in `previs/scenes.json`.

## Octane

No Octane render has been produced. The vendor's free-tier server and Blender
add-on are separate installations. The published stable add-on specifies
Blender 5.2.2, while this workstation uses Blender 5.3.1. The vendor forum
download endpoint returned a challenge to the local downloader. Account
authentication and compatible software remain to be established. No paid
service was purchased and no private scene was uploaded.

Vendor instructions
https://help.otoy.com/hc/en-us/articles/6727419073435-OctaneRender-for-Blender-Installation-Guide
https://render.otoy.com/forum/viewtopic.php?t=85972
https://docs.otoy.com/blender/AuthenticationAndInternetAccess.html

## Review boundaries

The 8K render and preview represent one camera view. The three overview
directions are derived from source keys and clamped to retain the platform.
They are separate from the immersive WebGL captures. Browser framebuffer
checks establish geometry and draw calls only. All visual approval remains
pending. Revisions to cutaway geometry require re-export and recapture.
