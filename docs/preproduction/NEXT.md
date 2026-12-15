# Resume checkpoint

Run `git status --short --branch` and `git log -2 --oneline` in the production directory. Preserve existing work.

Next executable task · improve the Asgard bridge arrival shot against `reference-art/asgard.png`. Use `assets/preproduction/bridge` and `previs/build_bridge.py` as an unapproved starting study. Add the surrounding spatial environment, architectural detail and material variation. Export a new version, capture two views, validate the geometry and camera clearance, then record an independent visual review. Do not overwrite the previous study or mark w4-9 complete until reviewed.

Then build the connected Stark exterior/interior and revisit the workshop study. Resume source-linked event work in R15 queue order. Update `EVENT_QUEUE.json` only with evidence-backed per-panel results.

## Local run

From the production directory:

```sh
python3 -m http.server 8767 --bind 127.0.0.1
```

Open http://127.0.0.1:8767/docs/preproduction/index.html . The book links playable geometry studies. Run `python3 serve.py 8766 --no-open` separately for the inherited gated pilot at http://127.0.0.1:8766/ .

## Rebuild and validate

Install `previs/requirements.txt` into a local virtual environment. Capture scripts currently select the installed macOS Google Chrome executable. Change the executable path for another machine. Start the loopback server above before running capture and browser checks.

```sh
python3 -m pip install -r previs/requirements.txt
python3 previs/build_bridge.py
python3 previs/build_workshop.py
python3 previs/audit.py
python3 previs/capture.py
python3 previs/capture_bridge.py
python3 previs/capture_workshop.py
python3 previs/capture_cutouts.py
python3 previs/boards.py
python3 previs/capture_boards.py
python3 previs/transition_specs.py
python3 previs/book.py
python3 previs/contact_sheet.py
python3 previs/verify.py
```

Run `previs/verify_pilot_local.py` with the separate pilot server running. Source baseline checks live in the extracted `reference/loreverse` checkout. Rebuilding assets overwrites the current study files, so checkpoint new revisions first.

## Migration

No public application migration is required. New files live under `previs/`, `assets/preproduction/` and `docs/preproduction/`. The inherited player and source registries are unchanged. No runtime configuration keys were added. Study URLs accept `id`, `angle` and `ui=1` for local review.
