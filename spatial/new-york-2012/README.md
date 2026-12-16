# Manhattan 2012 spatial study

The source event is w6-8. This editable, interpretive skyline and tower study
provides an establishing view and a locator. The portal and people remain
unmodeled. The architecture is a proposal and has no founder approval.
Underlying franchise rights remain unverified.

## Reproduce locally

From the production root, run

    blender -b -t 3 --python-exit-code 1 -P spatial/new-york-2012/build.py
    python3 spatial/new-york-2012/validate.py
    python3 previs/new-york-2012-pilot/prepare.py
    ../.venv/bin/python previs/new-york-2012-pilot/test_browser.py
    python3 -m http.server 8000 --bind 127.0.0.1

Open http://127.0.0.1:8000/previs/new-york-2012-pilot/ locally. Chrome and
Playwright are required for browser validation. Blender must include its glTF
importer and exporter. The config pins the inherited source hash and render
settings. Rebuilding changes output hashes, so regenerate the viewer pin and
rerun browser validation before reviewing the new version.

## Integration and review

This adds a separate study without modifying inherited models. The original
GLB is retained in a hidden collection in the blend. The export contains the
new geometry only. The browser requests geometry after title permission and
checks its hash. Camera playback, locator selection, keyboard orbit and return
are local interactions. Review visual fidelity, continuity and rights before
promotion. No migration to the final website is authorized by this study.

## Visual review

The rendered facades repeat and the tower silhouette is simplified. The study
needs a more distinctive street composition and source-specific staging before
it can meet the cinematic reference. The browser pass establishes interaction
function only.
