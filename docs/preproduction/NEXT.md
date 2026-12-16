# Current cinematic continuation

The active direction uses 2D circular diorama artwork. Historical 3D files remain preserved with their original limitations.

## Current status

The cinematic index covers 2,139 source events, 205 paths, 36 screens and 107 mapped navigation edges. Artwork is indexed for 779 events through 818 held files. Another 1,360 events lack indexed artwork. The 2,337 proposed framing crops reuse stills. Of 6,417 slots, 4,080 remain unbuilt. No independent shots or panels are approved.

The consolidated hash audit passed source and file checks with no missing files or hash mismatches. Its output is in the persistent checkpoint `qa-root-batch/rebuild-w4-w9.log`. The postvalidation log is `qa-root-batch/postvalidate-w4-w9.log`. Full crop integrity and linkage validation passed for 2,337 frames across 779 events. This does not approve independent shots. Browser review evidence covers specific 2D interactions and screen captures in `cinematic-qa/`. Historical WebGL evidence in `../../qa/r5/` and `../../qa/pilot_browser_results.json` does not certify current event coverage.

Generated images remain below native 8K. Additional checkpoint-only studies remain excluded or ambiguous and do not add coverage. Examples include w70-s2, w71-s1, w72-s2 and w83-s4. Tool-blocked outputs remain excluded. Source fidelity, rights and founder approval remain open.

## Next executable work

1. Use `CINEMATIC_ART_QUEUE.json` and `CINEMATIC_VISUAL_BRIEFS.json` to select an eligible unillustrated event. The queue retains 326 authored candidates on hold alongside 1,360 events without indexed artwork. Review the source and location before generation. Preserve IDs, source pages, prompts, hashes and visual limitations.
2. Inspect each generated image at full size for source fidelity and prohibited visual elements. Record the result and uncertainty. Keep blocked scenes excluded.
3. Rebuild the source-linked index, live map, queue, brief index, panels, director and storyboard with the existing scripts in `cinematic/`. Run source and review-note validators. Run the full panel validator after changes and reconcile the reports.
4. Continue independent visual review and soundtrack listening. Present the complete private package for founder and rights review after the remaining gates are satisfied.

The soundtrack readiness review, package hashes and audition montage are in `audio/`. The generated score remains a study and requires listening and rights review.

## Local review

From the production directory, run `python3 -m http.server 8767 --bind 127.0.0.1`. Open `cinematic/review.html` for the private review hub. Review `cinematic/director.html`, `cinematic/story-cut.html` and `cinematic/sound.html`. Held images and audio require explicit opt-in. Previews use 2D framing and dissolve.

## Policy reconciliation

The blocked-scenes list contains 35 IDs. Four also have indexed held art, namely `w11-s3`, `w39.4-1`, `w42.5-3` and `w47-1`. Keep those excluded from promotion. Thirty-one policy IDs have no indexed art. Recent blocked requests include `w80.8-s1`, `w82.5-s1` and `w82.8-5` and `w6-s8`. Do not retry them.

## Cache and direction reviews

The local metadata cache is stored under `.cache/` and ignored by Git. Set `LOREVERSE_ART_CACHE=0` to bypass it. Run `python3 -m unittest discover -s cinematic -p test_art_metadata_cache.py` from the production directory to check cache behavior. Three cache tests passed in the project environment. Run `../.venv/bin/python cinematic/coverage_audit.py --verify-hash` for a full byte check.

Camera and sound proposals for w30–w38 are in `cinematic/scene_direction_w30_w34.json` and `cinematic/scene_direction_w35_w38.json`. Their timing and image focus need source and visual review.

Pre-production remains on hold. Founder approval is pending and final website production has not been cleared.
