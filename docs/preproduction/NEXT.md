# Current cinematic continuation

The owner requested the 2D circular-diorama direction. The original 3D work
below remains preserved as historical, incomplete evidence.

1. Review the latest source-audit holds in the panel desk and the audit files
   listed by `cinematic/source_audit_policy.json`. Resolve each with an
   evidence-backed replacement or review. Do not promote held images.
2. The image agents reported a generation usage limit, with reset near
   2026-12-15 22:04 UTC. Check availability before resuming. The next unbuilt
   scene is w39.4-6, “Agents identify residents”. Generate a source-specific
   circular cutaway without flags or national symbols. Inspect the exact bytes
   and record provenance before sealing. Respect prior moderation blocks.
3. Rebuild in order with the project virtual environment.
   `cinematic/seal_reviews.py`, `cinematic/build_index.py`,
   `cinematic/build_panels.py`, `cinematic/build_storyboard.py`,
   `cinematic/build_director.py`, and `cinematic/export_shooting_script.py`.
   Then run the source-hold, panel-integrity and browser tests.
4. For authored cue changes, regenerate affected score reels with
   `cinematic/audio/render_reels.py --path-id <id>` and run
   `cinematic/audio/validate_reels.py`.
5. Continue scene-specific direction and distinct reviewed shot artwork.
   Founder approval and rights review remain open.

## Historical 3D continuation

# Next executable work

1. Finish the revised room cutaways using `diorama/render.py`, export their
   GLBs, and recapture their browser evidence. Compare each against its source.
2. Render the remaining 8K views and camera frames with
   `diorama/batch.py --full` and `diorama/shots.py --full`. Check disk space and
   render integrity after each batch.
3. Review inherited assets against the shooting Bible. Replace generic blocking
   with scene-specific architecture, characters, objects and historical states.
4. Author and capture the remaining source-event panels, preserving title
   permissions and separate continuities. Review source-linked camera clearance,
   object interactions and transitions individually.
5. Run independent visual and accessibility review, close issues and present the
   complete package for founder approval. Final website production remains held.

Run commands and limitations are in [the diorama guide](../../diorama/README.md).

### Current executable step

When image capacity returns, inspect the source contract and private visual
brief for `w39.4-6`. Generate one horizontal circular cutaway with neutral
civilian observation staging, no flags or national symbols. Inspect the
actual output for source fidelity and flags before recording its hash and
provenance. Keep the image held for founder review. Do not generate from
manual-review rows until their staging has been resolved.

Run `../.venv/bin/python cinematic/build_visual_brief_index.py --check` and
`../.venv/bin/python cinematic/coverage_audit.py --verify-hash` from the
production directory after any index change.
