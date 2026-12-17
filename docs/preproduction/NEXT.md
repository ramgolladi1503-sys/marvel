# Next executable work

1. Continue improving the opening Asgard, Wakanda and New York studies against the supplied floating-world references. Prioritize coherent silhouettes, layered terrain, detailed architecture, material variation and clean platform framing. Keep all outputs on HOLD until independent visual review.
2. Review the Stark award study for source-specific composition and cast/action fidelity. Record deficiencies before advancing other scenes.
3. Extend source-permitted scenes in the event ledger in bounded batches. Capture actual browser frames, test interactions and update the ledger after each batch. Preserve blocked records and distinct timeline permissions.
4. Complete the remaining screen transitions and scene-specific sound review. Run independent QA before requesting founder approval.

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
