# Resume checkpoint

Inspect the local branch with `git status --short --branch` and `git log -2 --oneline`. Preserve existing work.

## Next executable task

Continue refining the workshop replacement study against `reference-art/w1-s2.png`. The sculpt revision in `studies/workshop-sculpt` improves face geometry and hand placement. The device is held away from the patient and the action remains static. Improve the editable character and station geometry, author the non-graphic interaction motion, validate camera clearance, and capture new versioned frames. Record the source comparison and remaining defects. Keep the existing version until the replacement is reviewed.

Continue the opening trio and Stark visual review. The neutral evidence and sealed prop studies are available for w1-8 and w1-9. The w2-s2 apartment includes a tested breathing morph. The w2-s1 factory has an interpretive interior and blank calendar. The w2-s3 campus has a static recognition sightline. The w2-s4 cave includes tested rain motion and a static shelter pose. The w2-s7 bar is an interpretive static encounter. Then process remaining events from `EVENT_QUEUE.json`. Each event needs source-specific geometry, three actual frames, camera and interaction evidence, and review. Preserve source IDs and distinguish companion observations from recaps.

## Local review

From the production directory run

```sh
python3 -m http.server 8767 --bind 127.0.0.1
```

Open http://127.0.0.1:8767/docs/preproduction/index.html . The book links playable studies. The server exposes full spoilers locally.

## Validation

Install `previs/requirements.txt` in a local virtual environment. Browser capture scripts select the installed macOS Google Chrome executable. Start the loopback server before browser checks.

```sh
python3 previs/validate_studies.py
python3 previs/audit.py
python3 previs/book.py
python3 previs/coverage.py
python3 previs/verify_journey_v2.py
```

Study builders and capture scripts overwrite their current outputs. Checkpoint first and version new work. The visual gate remains on hold.
