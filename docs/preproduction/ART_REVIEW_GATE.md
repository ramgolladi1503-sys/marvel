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
