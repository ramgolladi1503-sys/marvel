# Next executable work

## Immediate image-coverage batch

Founder priority: generate and hash source-specific images across the remaining event backlog before expanding camera, sound, or scene-direction work. Latest hash-verified baseline (2026-12-18): 1,183 of 2,139 events have indexed image candidates; 956 have none. The requested 1,888-event target is 705 candidates away. The 1,223 image records include 40 alternatives and 3,549 proposed framing associations; these are not independent shots. Keep each new candidate private and source-linked. Do not illustrate neutral-slate-only or blocked records until their governing review changes. Keep source fidelity and rights holds explicit. Do not count repeated crops as independent images or shots.

The 956 uncovered events include source-location gaps, neutral-slate-only records, blocked scenes, and other events needing individual R15 source and content review. Do not override those gates or infer staging to reach the numerical target.

1. Select uncovered event IDs in bounded, non-overlapping batches from `CINEMATIC_ART_QUEUE.json`. Confirm each event's R15 visible-set policy, source description, chronology, permissions, and existing art map before generation. Skip events whose policy requires a neutral production slate or whose staging is unsupported.
2. Preserve each generated still with its source ID, exact or explicitly qualified prompt provenance, SHA-256, and a visual screening note in a held-candidate package. Inspect the exact image bytes for flags, symbols, text, logos, and watermarks before setting `flagReview` to PASS. Keep every image on source-fidelity and rights hold until reviewed.
3. After each accepted batch, update the cinematic art index and rebuild the event map, panels, storyboard, production index, and coverage reports. Verify hashes and source links. Keep cropped framing proposals distinct from unique scene images.
4. After the event image backlog is addressed, return to bespoke camera movement, sound, screen transitions, spatial evidence, independent review, and the complete S0.8 founder gate. The founder's approval of the panels presented earlier does not approve later images or close the full storyboard gate.

## Local review

From the repository root run

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

Open http://127.0.0.1:8765/cinematic/production-review.html or http://127.0.0.1:8765/previs/opening-overview/index.html . Sound is opt-in. Story details require the review permission prompt. These local review prompts are not production access controls.

## Reproduce the source and evidence checks

The five immutable archives are referenced by ignored links in `handoff/inputs/` on this machine. If the external volume is disconnected, restore access to the exact archives identified by `handoff/INPUTS.json` and `HANDOFF_SOURCE_LOCK.json` before running preparation.

```sh
(cd handoff && python3 prepare_inputs.py)
python3 cinematic/lock_sources.py --check
python3 studies/build_index.py --check
python3 studies/build_scene_routes.py --check
python3 cinematic/build_production_index.py --check
python3 cinematic/build_live_coverage.py --check
python3 previs/audit_event_frames.py --check
python3 previs/audit_spatial_sequences.py
python3 cinematic/build_composition_index.py --check
python3 previs/check_navigation_compositions.py
```

Browser checks additionally require Python Playwright and local Chrome. Set `CHROME_PATH` if Chrome is installed elsewhere. Run `cinematic/test_spatial_book.py`, `previs/check_event_review.py --studies` and `previs/opening-overview/test_browser.py` with that Python environment. Reports are written under `docs/preproduction/`.

The Asgard state comparison can be reproduced with `studies/test_state_comparison.py` using the Playwright environment.

Run `studies/test_scene_routes.py` with Playwright to verify the declared New York handoff. Only source-declared links to available studies can transition. Missing destinations remain on a slate.

5. Review the hospital balcony w14-s6 and Hong Kong street w14-s7 against the source and supplied references. Add the missing conversation and a reviewed reconstruction sequence before any approval. The street comparison currently cuts between two static states.
6. Extend geometry-backed transitions beyond the opening and atlas screens. Screens 06–11 now use held world geometry, with mobile world selection. Screens 01 and 02 have scoped browser evidence only. Run cinematic/screen-composition-entry/test_stage.py with the QA Python environment.

7. Review the Compound return and proposal framing. Add source-reviewed performance and dialogue staging before approval. The next source link from w22-4 to w22-5 still needs its own geometry.

8. Extend the source-matched scene preview to additional reviewed events and object bindings. Rebuild `python3 cinematic/build_scene_preview_map.py` after changing the spatial index. Screen 18 currently supports only the Asgard crossing and Hong Kong street state pairs.

For w18-11, verify the Oakland outreach location and source-specified participants before developing performance staging. The community exterior is interpretive and remains held.

Review r4 against the opening reference. The added meadow geometry improves surface detail, while the throne setting and character staging still require source review.

For w18-1, connect the valley and throne studies with a reviewed transition and source-specific character staging. Validate the hall design against the shooting Bible before promotion.

Review the valley-to-throne cut and its score with the source Bible. Reproduce with `python3 cinematic/sequences/w18-1/build.py --check` and the QA Python interpreter running `cinematic/sequences/w18-1/test_browser.py`.

Run the shared browser test with `cinematic/sequences/test_browser.py w6-8` or `w18-1` using the QA Python interpreter. Rebuild each sequence manifest with its local `build.py` after changing source geometry.

Reproduce the Asgard matched-state sequence with `python3 cinematic/sequences/w4-9/build.py --check` and the QA interpreter running `cinematic/sequences/test_browser.py w4-9`.

For w18-s2, verify the waterfall layout and encounter blocking against the source before promotion.

For w6-s7, review the restaurant and table continuity against the source. Stage the participants only after verifying their placement.

Review the w18-s5 laboratory and its character continuity against the source before promoting the study.

Review w18-s6 and w18-s7 against the source for setting, model design and character continuity.

Reproduce rig verification with Blender running `studies/restaurant-w6-s7-r2/check_rig.py`. Review anonymous blocking before any source-specific character work.

Review the Sanctum cloak display and casino layout against their source beats before adding character staging.

## Supplementary symbolic studies

`python3 cinematic/build_symbolic_studies.py --check` checks the five reviewed symbolic concepts. They are available under the matching title in the private production review. Resolve source staging and location before producing scene-specific art. Symbolic concepts do not count toward the 1,888-event target. The blocked `w82.8-5` candidate is preserved outside the review index.

## Importing reviewed scene candidates

After visually screening final images, run `python3 cinematic/import_reviewed_scenes.py --reviewed EVENT_ID` for a dry run. Add `--apply` to write held provenance, then run the existing seal, index, panel, storyboard and review rebuild commands. The importer does not grant source or founder approval.

## Generation constraints

Some image requests were safety-rejected and were not retried. Distinct eligible scenes have since generated successfully. No configured local image model was found in the checked locations. Continue with source-specific, flag-free artwork and visual review. Do not count excluded files or repeated crops.

Next executable task: continue bounded source-policy review of the remaining `MANUAL_REVIEW` queue before authoring event-specific image directions. The current queue has 1,492 manual holds, 197 held candidate rows, and no image-generation-ready uncovered jobs. Four existing stills (`w35-s2`, `w37-s7`, `w40.1-s1`, `w40.5-s1`) have restricted direction proposals; this changes no image coverage. The `w7-s5` airliner context study remains outside the index. The new `w1-1` convoy-aftermath and `w1-2` electromagnet revisions are preserved in a non-indexed package for review; existing indexed art remains untouched and coverage is unchanged. Parallel review found no high-confidence low-risk uncovered scenes in the examined w1–w56 ranges; `w7-s5` remains context-only. `w62-s3` and `what1.8-s1` also have restricted proposals, and their images remain held. Clear only a specific manual hold when source evidence supports the direction; do not convert neutral-slate policy or safety-rejected records into image jobs. Once source review establishes a clear, permitted direction for an uncovered event, generate one still, screen the exact bytes, and use `cinematic/import_reviewed_scenes.py` dry-run then apply; rebuild indexes and validations as documented above.
