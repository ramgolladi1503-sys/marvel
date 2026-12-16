# Current cinematic continuation

The active direction uses 2D circular diorama artwork. Historical 3D files and
scoped spatial studies remain preserved with their original limitations.

## Frozen status

The cinematic index covers 2,139 source events, 205 paths, 36 screens and
107 mapped navigation edges. Artwork is indexed for 812 events through 851
held files. Another 1,327 events lack indexed artwork, including 31 blocked
or excluded IDs. The 2,436 proposed framing slots reuse stills. Of 6,417 slots,
3,981 remain unbuilt. No panels or events are approved.

There are 29 original editorial score mixes and 87 stems in
`docs/preproduction/cinematic-editorial-audio/`, 38 editorial direction
proposals in `cinematic/review_direction_addenda.json`, and 10 scoped
spatial studies. The score and direction are studies awaiting review.
Spatial evidence covers named tests only. Image generation remains below
native 8K. Source fidelity, rights and founder approval remain open.

## Local review

From the production root, run

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

Open http://127.0.0.1:8765/cinematic/production-review.html for the unified
review, or `cinematic/review.html`, `cinematic/director.html`,
`cinematic/story-cut.html`, `cinematic/sound.html` and
`spatial/index.html` for the individual views. Media requires explicit
permission. The 2D framing and dissolve previews are proposed motion.

## Next executable work

1. Review the remaining eligible source beats in
   `CINEMATIC_ART_QUEUE.json` and `CINEMATIC_VISUAL_BRIEFS.json` under
   `docs/preproduction/`. Keep blocked IDs and hashes excluded. Preserve
   source IDs, prompts, hashes and limitations.
2. Inspect new images at full size for source fit, identity, flags and unwanted
   marks. Record the decision and stage only eligible candidates. Review
   alternatives against the existing artwork.
3. After intake, seal reviews and rebuild from the production root:

   ```sh
   set -e
   P=../.venv/bin/python
   "$P" cinematic/seal_reviews.py
   for step in build_index build_live_map build_director build_panels build_art_queue build_visual_brief_index build_storyboard build_screen_studies; do
     "$P" "cinematic/$step.py"
   done
   "$P" cinematic/coverage_audit.py --verify-hash
   "$P" cinematic/art_release_gate.py
   "$P" cinematic/validate_panels.py
   "$P" spatial/build_coverage.py
   "$P" cinematic/build_production_index.py
   "$P" cinematic/validate_production_index.py --verify-media
   "$P" cinematic/test_production_review.py
   ```

4. Stop on failure. Recheck affected browser captures and listening evidence.
   Validate spatial manifests with `python3 spatial/build_spatial_index.py
   --check`. Review `PRODUCTION_REVIEW.md` and `HELD_CANDIDATES.md` for
   the current gates and candidate exclusions.
5. Complete independent shot creation, visual and sound review, rights checks
   and founder approval before any final website production.

The local metadata cache is under `.cache/`. Set `LOREVERSE_ART_CACHE=0` to
bypass it. No public deployment or external publication is part of this review.

## Frozen review boundaries

The workspace scan found no project AGENTS.md or Agent OS configuration and
no Aixion bridge was available. No Agent OS transitions or evaluations were
run. Keep all results on hold pending independent review.

The next-wave A and B checkpoints are outside the indexed production set.
Review their individual decisions before any intake. The source, rights and
founder gates remain open even for visually eligible candidates.

The five eligible wave A and B stills are packaged in
`navigation-december-17d` and `alternate-december-17c`. One wave B still
is excluded. Follow the package verification and importer dry runs in
`HELD_CANDIDATES.md` before any write. These candidates are outside the frozen
812-event count.

## Submission deadline

The original four-hour submission target has elapsed. The package remains
incomplete. The next executable task is the reviewed five-candidate intake
above, followed by index and browser revalidation. Continue source-specific
artwork and independent shot creation across the remaining events. Founder
approval remains required before final website production.
