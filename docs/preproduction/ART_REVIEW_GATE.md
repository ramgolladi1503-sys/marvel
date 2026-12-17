# Scene composition review

The checkpoint viewer displays a hash-bound visual observation where one has
been recorded. A composition observation does not establish character identity,
location accuracy, rights, or founder approval. Rejected images remain in
excluded-art as evidence. Their hashes and paths are blocked in art_policy.json.

To update a note, edit cinematic/visual_review_notes.json with the current
image SHA-256 and an observation. Keep productionApproved false. Rebuild the
checkpoint index before opening the viewer.

Run from the repository root

    python3 cinematic/build_checkpoint_review.py
    python3 cinematic/build_checkpoint_review.py --check
    python3 -m unittest discover -s cinematic -p 'test_checkpoint_visual_review.py'
    python3 -m http.server 8765 --bind 127.0.0.1

Open http://127.0.0.1:8765/cinematic/checkpoint-review.html?scene=w27-s7 .
The visual review card appears with the scene details. Existing production
assets are unchanged. To reverse this change, revert the corresponding commit
and rebuild the index. Retain the rejection record for subsequent review.

## Import a reviewed batch

Prepare a JSON recipe with a unique batch name and one record per scene.
Each record needs `id`, `image` (local PNG path), `sha256`, `prompt`,
`observation` and `focus` (two coordinates between 0 and 1). The observation
must describe what is actually visible. Exclude mismatches from the recipe
and retain their review records separately.

    python3 cinematic/import_checkpoint_batch.py /path/to/recipe.json
    python3 cinematic/import_checkpoint_batch.py /path/to/recipe.json --write
    python3 cinematic/build_checkpoint_review.py
    python3 cinematic/build_checkpoint_review.py --check
    python3 -m unittest discover -s cinematic -p 'test_import_checkpoint_batch.py'

The first command validates without staging artwork. The write option creates
held studies and updates the framing and review notes. It does not grant
production approval. Rebuild the index and run browser QA after importing.
The import uses the existing review-import lock. To undo a committed batch,
revert its commit and rebuild the index.

## Screen navigation verification

The private review viewer can be checked for every declared choice at both
frame sizes. This verifies emitted edge IDs and loaded destinations. It does
not verify production transitions, permissions or founder approval.

    python3 cinematic/test_screen_navigation_browser.py --output docs/preproduction/qa/SCREEN_NAVIGATION_BROWSER.json

The command requires Playwright and Chrome. Set `CHROME_PATH` to a Chrome
executable if it is installed elsewhere. A failed choice is recorded in the
report and causes a nonzero exit.
