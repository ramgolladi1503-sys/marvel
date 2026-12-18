# Loreverse pre-production status

**HOLD. No image or panel has founder approval. All active candidates remain held, and the complete storyboard is not ready for production.**

### Current image coverage reconciliation · 2026-12-18

The canonical index at checkpoint `31dd77e` contained candidates for 1,172 event IDs. Commit `872f625` added two new source-linked event candidates (`w33-s5`, `w7-s5`), bringing the hash-verified index to 1,174 events and 1,221 image records. The earlier 1,182/1,183 figures do not match either committed index and are superseded. The 1,174 links include 674 audit-only candidates whose R15 policy requires a neutral slate. Effective scene-image coverage is therefore **500 events**, with **1,590** policy-required neutral slates and **49** events still lacking either an eligible scene image or a slate (38 manual editorial/source clarification, 8 blocked, 3 safety no-retry). All approvals remain zero.

The [private production review](../../cinematic/production-review.html) links source records, held artwork, spatial evidence and camera contracts. The [opening overview](../../previs/opening-overview/index.html) combines three genuine spatial studies. The [live coverage report](LIVE_COVERAGE.json) and [event ledger](LIVE_EVENT_COVERAGE.json) distinguish stored evidence from approval.

## Gates

| Gate | Status | Remaining work |
|---|---|---|
| S0.1 | PARTIAL | Five archives, three source files and 86 inherited GLBs match the source lock. Source fidelity, rights and visual review remain open. |
| S0.2 | PARTIAL | 36 held desktop and mobile compositions and 107 tested review-shell routes. Screens 01–03 include a WebGL opening stage and entry choices. Screens 06–11 use available held world geometry, camera approach and responsive controls. Remaining cinematic transitions and screen approval remain open. |
| S0.3 | HOLD | 2,139 events and 6,417 panel slots indexed. 1,174 held candidate links include 674 audit-only slate-policy records; effective scene-image coverage is 500 events. There are 1,590 neutral slates and 49 events without either treatment. Zero images or panels are approved. |
| S0.4 | HOLD | The 86 inherited models have structural identity checks. Source-specific visual improvement and full model review remain open. New editable studies are provisional. |
| S0.5 | PARTIAL | Opening overview and scoped scene cameras support interaction. Complete scene-specific choreography and transitions remain open. |
| S0.6 | PARTIAL | Private review tools and linked event records exist. Full approved visual and sound programme remains open. |
| S0.7 | HOLD | Scoped Chrome/WebGL, routing, hash and interaction checks passed. Independent visual review, rights and device performance remain open. |
| S0.8 | HOLD | No founder approval is recorded for any image or panel. Full S0.8 remains open until the complete storyboard, image fidelity, rights and technical gates are ready. |

## Evidence limits

### Handoff source preparation · 2026-12-18

Ran `python3 prepare_inputs.py` from `handoff/`. SHA-256 verification passed for all five immutable archives (`repo`, `r5`, `r6`, `r7_r16`, and `s0`); the existing extracted references matched and were preserved. The authoritative digests and extraction targets are in [INPUTS.json](../../handoff/INPUTS.json). The preparation script reported no Git working-tree modifications.

### Pre-production validation sweep · 2026-12-18

The source lock check passed for five archives, three narrative sources and 86 matching inherited models. Study indexes passed for 44 revisions and 30 events; the production index passed for 205 paths, 2,139 events, 6,417 panels, 36 screens and 107 transitions. Live coverage validated all indexed records with zero approvals. All 36 desktop/mobile compositions, 107 navigation destinations, 21 stored event-frame records (63 slots), and three spatial studies (nine frames) passed their structural checks. These checks do not establish source fidelity, rights, image approval, visual quality or production readiness.

### Historical image checkpoint · superseded 2026-12-18

The archived checkpoint reported 1,182 events and 1,227 image records. Its event count does not match the committed index at `31dd77e` (1,172) or `872f625` (1,174); do not use it as the current image-coverage figure. The committed-index comparison and current neutral-policy reconciliation above supersede it. Its zero-approval and non-release caveats remain applicable.

### Additional image candidates · 2026-12-18

Event `w8-s2` (“A dropped object loops through space”) now has a second source-linked diorama candidate. Independent visual review found no flags, national symbols, insignia, logos, readable text, watermarks, people, or violence. The image uses one unmarked capsule-like object and a loop arc in a generic warehouse; object identity, architecture, and trajectory remain interpretive. The earlier still remains preserved. Both are held for source-fidelity and rights review; the alternate adds no event coverage or approved panel. See the [candidate package](held-candidates/20261218-scene-w8-s2/manifest.json) and [independent review](cinematic-qa/visual-reviews/w8_s2_20261218.json).

An attempted `w6-s1` (“Selvig reports unstable energy”) image was excluded because it depicts a woman-presenting researcher for the named Selvig beat and adds an elaborate apparatus. The exact image and exclusion finding are preserved in [the non-indexed archive](held-candidates/non-indexed-20261218-w6-s1/manifest.json); it contributes no event-art or panel coverage. The generation prompt was not retained verbatim.

Event `w9-s7` (“Bucky reads his own history”) now also has a second held diorama candidate: an anonymous figure faces a blank gallery display. Independent review found no flags, symbols, logos, readable text, or watermark. The blank display avoids inventing the history’s content; identity, likeness, exact museum, exhibit and staging remain unverified. This alternate adds no event coverage and remains unapproved. See the [candidate package](held-candidates/20261218-scene-w9-s7/manifest.json) and [independent review](cinematic-qa/visual-reviews/w9_s7_20261218.json).

Event `w5-s4` (“Steve performs for bond buyers”) now has a second held candidate: an anonymous performer on a provisional stage before a seated audience. Independent review found no flags, national symbols, insignia, text, logos, or watermark. Performer identity/likeness, exact venue, historical details and audience purpose remain unverified. It adds no event coverage or approval. See the [candidate package](held-candidates/20261218-scene-w5-s4/manifest.json) and [independent review](cinematic-qa/visual-reviews/w5_s4_20261218.json).

Two additional alternatives are now indexed as held candidates: `w4-s2` depicts a forearm changing skin color in a provisional stone chamber, and `w27-s7` depicts a folded paper being put into a jacket pocket in a generic café. Independent reviews found the visible actions legible but noted interpretive scale, setting and staging; identities, likenesses, exact locations and rights remain unverified. Both packages preserve source linkage, image hashes and reviews. Neither adds event coverage or approval. A `w8-s7` draft was excluded because its throne-departure gesture did not establish refusal and its costume/likeness were invented; the image is preserved outside the index. The initial and revised `w27-s7` drafts are preserved in the non-indexed history archive.

An earlier `w7-7` candidate and a `w26-3` candidate were removed from scene-art coverage after contract audit confirmed R15 neutral-slate-only policies. Their image files remain preserved and hash-recorded as excluded; the events now use neutral slates. `w31-1` remains neutral-slate-only and has no indexed scene art. These policy corrections leave 1,182 events with held image candidates and 901 neutral slates.

### Neutral slate delivery · 2026-12-18

Generated 901 editable SVG production slates for uncovered events whose R15 policy says “Neutral production slate only.” Each shows the source event ID and source detail, and explicitly depicts no location, action, or camera path. The [slate manifest](NEUTRAL_SLATES.json) records each policy, output path, SHA-256, and `countsForEventArtCoverage: false`; these graphics are not scene artwork and add no event-art or panel-slot coverage. The reproducible builder is [build_neutral_slates.py](../../cinematic/build_neutral_slates.py). Its tests cover source-policy filtering, coverage exclusion, deterministic output, and unsafe IDs. The current hash audit remains 1,182/2,139 events with image candidates, 3,546/6,417 proposed slot associations, and zero approved panels. There are 957 events without indexed scene art; 901 have separate neutral slates, which do not count as scene art or panel slots. The 56 events without either indexed scene art or a slate are under manual review (46), explicitly blocked (8), or safety no-retry (2).

The current spatial studies do not meet the supplied reference quality. Geometry and browser captures demonstrate rendering and interaction only. Legacy 2D artwork and framing remain separately labeled. No captured frame establishes canonical location fidelity or permission to publish. No final website production or deployment is authorized.

A held diorama candidate for `w41.4-s1` (“Sif repeats a confrontation”) is now source-linked in the art map. Its repeated reflections are an editorial metaphor; independent review found no flags, symbols, logos, text, watermarks, weapons or violence. The exact Time cell, identities, likenesses, staging and continuity remain unverified. The image stays on source-fidelity and rights hold, receives no founder approval, and is not a verified location reconstruction. Three 2D framing crops were rendered from this one still; they are not independent shots. See the [candidate manifest](held-candidates/20261218-scene-w41.4-s1/manifest.json).

The [candidate history audit](CANDIDATE_HISTORY_AUDIT.json) currently covers 156 scene IDs with saved candidate records in preserved manifests; 150 have one distinct saved image and 6 have multiple. This inventory includes excluded/non-indexed drafts and does not equal event-art coverage. This counts saved manifests, not provider attempts, so unrecorded or failed generations cannot be inferred. Recent held scenes also reuse the same still across establish, approach and hold slots, which does not constitute three distinct shots. All candidates remain unapproved. Two separate requests were safety-rejected and recorded in `cinematic-qa/generation-rejections-20261218.json`; neither produced an image or counts toward coverage, and those requests were not retried. Other unsuitable drafts are recorded separately as excluded, not counted.

The unsupported Thor-expression cue for artifact-only event `w4-8` has been removed from the camera direction and all three generated storyboard cues. The candidate remains held and the other issues listed in the [scene direction audit](cinematic-qa/scene-direction-audit-20261217.md) remain open.

Event `w5-1` now has one source-linked circular-diorama reference candidate. Its training-ground layout and staging are explicitly interpretive because the source contract supplies no location or model. The review confirms no visible flag, national symbol, insignia, logo, readable text, or watermark. Direction now focuses on the protective cover and inert grenade, not a generic reaction. The candidate remains source-fidelity held and is not WebGL evidence.

The held visual batch now also includes `w5-4` (Erskine aftermath), `w5-5` (captive discovery), `w5-6` (prisoner rescue), `w5-7` (train fall), `w5-8` (cube handling), `w5-9` (Schmidt disappears), `w5-10` (plane ditching), `w5-s1` (alley interruption), `w5-s3` (camp pole lowering), `w6-4` (carrier damage consequence), `w6-s2` (interrogation reversal), `w6-9` (Original New York 2012 skyline aftermath), `w6-10` (abstract missile-redirection marker), `w6-s5` (conditioning-break observation study), `w6-s6` (speech-interruption observation study), and `w18-s1` (museum evidence-marker study). The w5-10 aircraft, pilot gear and frozen water; w5-s1 alley dressing/wardrobe; w5-s3 camp dressing; w6-4 carrier/damage geometry; w6-s2 warehouse/wardrobe; and w6-9 skyline, damage and portal-like sky glow remain interpretive. The w6-10 abstract marker follows its authored direction, but no physical route is verified. Source fidelity remains unverified. The seven images from the earlier batches were visually checked for flags, national symbols, insignia, logos, watermarks and readable text; none were observed. w5-s3 contains a bare pole with no flag or cloth, in accordance with the founder restriction. The w5-10 cross-story link to w22-14 remains separately permission-gated; w5-s1, w5-s3, and w6-s2 remain observations, not recap beats. w6-4 follows the authored damage-state direction without showing the attacker or reenacting the attack; its current-title route to w6-5 remains explicit. These are hash-sealed held reference images, not approved shots, 3D models, or WebGL evidence. Two Codex w6-s7 diner attempts were independently excluded because even the reduced anonymous table-and-food staging exceeded the source detail; both are preserved with rejection findings in the persistent checkpoint, not indexed. The w6-s5 carrier deck and abstract light trace, and the w6-s6 elevated terrace and anonymous figures, remain interpretive; neither image establishes exact characters, sets, expressions or choreography. Their authored camera directions now focus on the abstract trace and wide interruption composition; character identity, expression and exact staging remain unverified. A corrected neutral-slate w6-s8 image is preserved in the checkpoint only because the event is on `cinematic/blocked-scenes.json`; it was not indexed. The earlier w6-s8 portal composition is excluded for conflicting with R15’s neutral-slate-only policy. These are held reference stills, not approved shots, 3D models or WebGL evidence. The w18-s1 gallery, visitor and displayed vases remain interpretive; the blank plinth does not verify the stolen object or Erik’s identity, and R10 object binding remains REVIEW_REQUIRED. Historical checkpoint, superseded by the hash-verified checkpoint above: 861 of 2,139 source events had indexed art (900 held image files and 2,583 reused-image framing crops), with 1,278 events lacking indexed art. Automated per-image approval seals were zero; founder panel-set approval was recorded separately below.

That historical refresh passed held-package verification, import dry-runs, 107-route browser navigation review, 36/36 composition checks, production-index construction, 2D crop/link integrity (2,583 frames; 6,417 required slots), and artwork audit (903 files sealed; image SHA-256 verification passed at that checkpoint). The evidence verifies the exact stated scopes only; it does not certify independent shots, source fidelity, rights, WebGL coverage, or founder approval.

Event `w6-12` is explicitly staged as a mid-closure still. Its director cue no longer names a control room, states that the final closed state is missing, and does not present map or companion routes without destination IDs. This source beat remains visually incomplete and unapproved.

The [opening stage test](qa/OPENING_STAGE_TEST.json) records desktop and mobile framebuffer checks and the animated and reduced-motion routes. The [street comparison test](qa/street-state-comparison/manifest.json) records two aligned interpretive states. The hospital balcony and Hong Kong street remain held architectural studies with no approved performances or reconstruction animation.

This checkpoint adds no runtime configuration keys. The existing CHROME_PATH override selects Chrome for browser tests. Reproduce the opening test with the QA Python environment and run studies/test_street_comparison.py for the street comparison. Review the captures locally before promoting any study.

The [atlas captures](screen-composition-atlas/manifest.json) include actual draw-call, framebuffer and camera evidence for screens 06–11. Only Asgard, Wakanda and New York studies are available in that stage. Titan, TVA and Malibu remain unmodeled there. Screen 10 demonstrates a proposed camera move over an exterior study. Screen 11 still needs reviewed interiors and object-specific geometry.

The Compound studies w22-3 and w22-4 share an interpretive facility design with distinct camera framing. The [handoff test](qa/COMPOUND_ROUTE_TEST.json) verifies consent, destination geometry and camera restoration. Scott’s performance and the proposal remain unmodeled.

Screen 04 now uses a modal permission picker. Screen 12 filters safe title metadata by source format and session permission. Reproduce the metadata with `python3 cinematic/screen-composition-types/build_title_metadata.py --check`. Source format is classified from the atlas cast link domain and remains unclassified when no matching link exists.

Screens 15–17 can open source-matched held spatial studies after title permission. Screen 16 plays and scrubs the authored camera rail. Screen 18 compares the two available source-matched state pairs and holds other events. The [scene preview test](qa/SCENE_PREVIEW_TEST.json) covers permission, camera movement, responsive rendering, a state comparison and the unavailable slate. Object-specific geometry and performances remain unapproved.

Screens 19 and 20 now use the source-ordered rail and declared relationships. Cross-title links require independent permission. The [story connection test](qa/STORY_CONNECTION_TEST.json) verifies cancellation and an unavailable destination. Reproduce the per-title relationship metadata with `python3 cinematic/build_scene_links.py --check`.

Screen 33 restores a saved camera frame within the current study session. Screen 35 uses a permission-gated spatial preview with a collapsible action sheet. The scene preview browser test verifies restoration on desktop and mobile.

The held outreach study w18-11 now uses a low-rise Oakland community exterior with masonry, glazing, courtyard planting and an entrance inspection point. The source specifies Oakland outreach. The building design and performances remain unverified.

The held Wakanda opening revision r4 adds 8,968 rooted meadow tufts to the editable scene and GLB. Browser rendering and camera checks passed. The throne scene and reference-quality finish remain unverified.

The w18-1 throne hall now provides an additional editable ceremonial setting and browser evidence. The preceding valley revision remains preserved. The hall is interpretive, with character performance and the exterior-to-interior transition still held.

The [valley-to-throne sequence](../../cinematic/sequences/w18-1/index.html) cuts between two geometry-backed studies, with an optional source-timed score. Desktop and mobile browser evidence is in [the sequence manifest](qa/w18-1-sequence/manifest.json). This remains an editorial proposal. Character staging and visual approval are open.

The shared sequence player also supports the [New York continuation](../../cinematic/sequences/w6-8/index.html). Its source-declared next link, geometry and camera cuts passed [desktop and mobile checks](qa/w6-8-sequence/manifest.json). Action staging and sound remain unapproved.

The [Asgard comparison](../../cinematic/sequences/w4-9/index.html) cuts between the two stored geometry states at the same camera pose. [Browser evidence](qa/w4-9-sequence/manifest.json) verifies the matched pose and mobile reduced-motion controls. The intervening action remains unstaged.

The held w18-s2 waterfall adds an editable cliff, textured pool, foliage and browser camera evidence. The encounter and exact location remain unverified.

The held w6-s7 restaurant adds an editable interior, baked GLB, table inspection and an optional source-timed score. The actual site, participants and performances remain unverified.

The held w18-s5 laboratory adds an editable cutaway, camera, inspection point and optional timed score. Character placement and treatment remain unverified.

The held w18-s6 ancestral landscape and w18-s7 Oakland design room have editable geometry, browser captures and optional timed scores. Character staging and source fidelity remain unverified.

The held restaurant revision adds three anonymous seated blocking rigs and a separate skinned, animated GLB. [Rig evidence](../../studies/restaurant-w6-s7-r2/rig-evidence.json) verifies mesh deformation and the exported skins. The WebGL viewer shows the baked blocking frame. Character identity and performance remain unapproved.

The held w14-s5 Sanctum and w18-s3 casino studies include editable geometry, camera captures and optional timed scores. Their settings and character staging remain unverified.

The Stuttgart civic square (w6-s3), museum gallery (w18-s1), and diner (w4-s3) have editable interpretive settings and browser interaction evidence. The performances, source-specific details and reference-quality finish remain on hold.


## Latest image batch · 2026-12-17

Ten distinct Codex-generated stills are source-linked to `w10-1`, `w10-9`, `w17-7`, `w17-8`, `w19-5`, `w19-9`, `w20-6`, `w22-10`, `w40.1-s1`, and `w41.1-2`. They passed exact-byte flag/symbol/text screening and are indexed as `HOLD_SOURCE_FIDELITY_REVIEW`; scene staging, exact geometry and rights remain unresolved. The `w10-1` agent package did not retain the provider prompt verbatim; active provenance identifies its text as a review brief. `w17-8` has no verified timeline, so none is asserted. `w19-5` retains the R10 current-title permission gate to `w19-6`. `w40.1-s1` is only a provisional museum-gallery blocking study under R15, not a verified museum set. A `w17-5` package was excluded after SHA-256 showed its PNG was byte-identical to the `w10-1` image despite a Sakaar manifest; it does not count for `w17-5`. A separate `w4-9` candidate is an alternate for an already covered event and adds no event coverage. Coverage after rebuild: 861/2,139 events with art, 900 held image files, 1,278 events without indexed art, 2,583 proposed crops, 3,834 panel slots without crops, and zero approved independent shots. The founder's earlier panel-set approval is recorded in `COVERAGE.json`; it does not approve these ten images or close S0.8.

## Current image checkpoint

The cinematic index contains 1,182 of 2,139 events with held artwork, 1,227 held image files and 3,546 proposed framing crops. The remaining 957 events have no indexed scene candidate. There are 2,871 panel slots without crops and zero approved independent shots. The 1,888-event image target is 706 candidates away. New scene candidates remain subject to source-fidelity and rights review.

## Current image batch

1,182 of 2,139 events have indexed held candidates, including 1,227 image files and 3,546 reused-still framing crops. The 1,888-event target needs 706 more distinct event candidates. Independent shots, source fidelity, rights and final founder approval remain open.

Source review excluded mismatched images recorded in [the fidelity exclusions](../../cinematic/fidelity_exclusions.json). Original files remain preserved. Excluded images do not count toward coverage.

Some artwork requests were safety-rejected without retries. Distinct eligible scenes continue. See [next steps](NEXT.md). Source-fidelity exclusions remain preserved and excluded from coverage.


### Image candidate wave · 2026-12-18 · c3

Two source-linked candidates were added as held references: `w20-s6` (exhausted person struggling in water beside a ferry) and `w80.3-s1` (captives notice light at a detention-site door). Independent exact-image review found no flags, national symbols, readable text, logos or watermarks. The ferry, room, figures and staging remain interpretive; the `w80.3-s1` door does not verify a usable escape route. The `w20-s6` original provider prompt was not retained; its checkpoint records a reconstructed prompt brief. Neither image is approved, rights-cleared, or WebGL evidence. A second `w80.3-s1` image is preserved as a non-indexed alternate and does not add event coverage. The `w4-10` falling-figure image is preserved as excluded because its physical diorama platform conflicts with R15 neutral-slate-only policy.
## Workspace storage

See [the storage report](WORKSPACE_STORAGE.md): 1,615 exact duplicates were removed from the generated-image cache, 625 unique PNGs were preserved, and `df` showed about 0.82 GiB reclaimed.

### Manual-review image drafts · 2026-12-18 · c4

Three generated drafts were preserved in the [non-indexed archive manifest](held-candidates/non-indexed-20261218-c4/manifest.json) and did not change event coverage. The archived images are [`w22-s1`](held-candidates/non-indexed-20261218-c4/w22-s1.png), [`w61-s3`](held-candidates/non-indexed-20261218-c4/w61-s3.png), and [`w46-s4`](held-candidates/non-indexed-20261218-c4/w46-s4.png). `w22-s1` visually fits the broad family-loss consequence but its source visual brief requires manual editorial review. `w61-s3` was excluded because the lounge/dance staging goes beyond the brief. `w46-s4` was excluded because the image does not make the scent-memory beat legible. All three R15 visual briefs were `MANUAL_REVIEW`; the source queue now preserves that status instead of presenting them as ready for generation. At that checkpoint, six queue regression tests passed and image coverage was 1,180/2,139; none of those three drafts was indexed or approved.

### Source-policy queue correction · 2026-12-18

The art queue reads each event's R15 `visible_set_policy` and fails closed if a source contract or event policy is missing. Neutral-slate-only records are held for manual review: this corrected 96 entries previously labeled `ART_REQUIRED` and 236 existing candidate rows whose source policy also forbids location geometry/camera-path claims. After indexing three candidates below, queue counts were 1,496 `MANUAL_REVIEW`, 193 `CANDIDATE_HELD`, 0 `ART_REQUIRED`, and 0 `DIRECTION_REQUIRED`. Current indexed image coverage is 1,183/2,139; approved independent shots remain zero.

### Held image candidate · 2026-12-18 · what1.6-s1

One image for `what1.6-s1` (“Tony challenges Erik”) is now indexed as source-fidelity-held art and mapped to three proposed 2D framing crops. The exact image was screened for visible flags/national symbols, readable text, logos and watermark; an independent reviewer agreed that the generic lab exchange fits broadly, but noted facial stylization may be actor-referential. Do not assert character identities. The room, wardrobe and staging remain interpretive; likeness, rights and founder approval remain unresolved. The image is not WebGL evidence or an approved shot. See the [held candidate](held-candidates/20261218-scene-what1.6-s1/what1.6-s1.png) and [manifest](held-candidates/20261218-scene-what1.6-s1/manifest.json). Browser routing still covers all 107 declared routes; panel-integrity validation reports 3,549 proposed crops across 1,183 events and zero approved independent shots.

### Held image candidate · 2026-12-18 · w53.7-s1

One image for `w53.7-s1` (“Heather defends herself”) is now indexed as a source-fidelity-held candidate and mapped to three proposed 2D framing crops. The authored brief describes an office conversation; the image shows two adult women, one speaking and one listening, on the requested floating cyan/gold diorama. Independent review found no flags, national symbols, readable text, logos, watermark or violence. The faces, clothing, office decor, documents/books and staging are interpretive; identities and likeness are not asserted. Rights, source fidelity and founder approval remain open. See the [held candidate](held-candidates/20261218-scene-w53.7-s1/w53.7-s1.png) and [manifest](held-candidates/20261218-scene-w53.7-s1/manifest.json).

### Held revision candidate · 2026-12-18 · w39.1-s1

The replacement for `w39.1-s1` now depicts one stylized, non-identifiable figure striding past seated workers in a generic office, making the source’s relative-pace beat legible. Independent review found no flags, national symbols, readable text, logos or watermark. Desks, laptops, partitions, workers and staging are interpretive; no canonical character identity, office, animation or movement path is asserted. The prior static image remains preserved as `EXCLUDED_FIDELITY`; the new image is linked as a revision candidate and remains source-fidelity/rights held, not approved. See the [revision candidate](held-candidates/20261218-revision-w39.1-s1/w39.1-s1.png) and [manifest](held-candidates/20261218-revision-w39.1-s1/manifest.json).

### Source-backed direction · 2026-12-18 · w62-s3

The existing held `w62-s3` image’s metallic board-shaped object is supported by the linked plot source; a source locator and excerpt hash are recorded in the [evidence note](source-notes/w62-s3-plot-evidence-20261218.md). Its visual brief now directs only an anonymous researcher examining an unmarked object in a provisional lab. The image remains `HOLD_SOURCE_FIDELITY_REVIEW`; identity, exact laboratory, equipment, board function, result, rights and approval remain open. This changes no image coverage.

### Held direction proposal · 2026-12-18 · what1.8-s1

The existing `what1.8-s1` candidate now has a restricted direction proposal: two anonymous figures locate an unmarked folder in a provisional archive study. Independent review confirmed the broad beat and style, while identifying the elaborate archive, props, clothing and staging as interpretive. No identities, file contents, discovery method, exact setting or chronology are asserted. The image remains source-fidelity- and rights-held; no new image or coverage was added.

### Held direction proposals · 2026-12-18 · w35-s2, w37-s7, w40.1-s1, w40.5-s1

Four existing held images now have narrow direction proposals: a garden conversation related to Sam remembering training, a shield discussion, throwing practice, and a metallic mask beside Franklin. The exact stills were inspected; no flags, national symbols, logos, readable text or watermarks were observed. Figures, likenesses, locations, staging and prop details remain interpretive. The proposals explicitly avoid depicting an unverified flashback, throw animation, mask ownership or exact identities. All four remain `HOLD_SOURCE_FIDELITY_REVIEW`; rights and founder approval remain open. This changed the queue from 1,496 manual holds / 193 held candidates to 1,492 / 197, but added no image files, events or framing slots. Coverage remains 1,183/2,139 events, 1,223 image records, 3,549 proposed crops and zero approved panels.

### Opening-scene revision candidates · 2026-12-18 · w1-1 and w1-2

Two non-indexed revisions now target the opening storyboard. `w1-1` shows a stopped three-vehicle convoy with a cracked windshield and no people, weapons or visible injuries; two independent reviewers found no flags, national symbols, readable text, watermarks or legible logos. It does not depict Tony, his injury or the ambush, and the R15 injury marker is absent. `w1-2` shows an anonymous cave treatment with a wired chest device; reviewers found the fitting action legible but could not verify the device function, character identities, likenesses or exact cave. Neither image is approved or credited as event coverage. Both are preserved in the [held package](held-candidates/non-indexed-20261218-c6/manifest.json); local recovery copies remain in the persistent checkpoint. Dry-run, image/hash and package verification passed. The earlier travel-only convoy generation is retained in the checkpoint as context-only and is not mapped to the event. Existing indexed artwork remains untouched; source fidelity, rights and founder review remain open.

The [interactive opening revision board](OPENING_REVISIONS_REVIEW.html) compares indexed and held stills, reveals source notes only on click, previews proposed 2D crop timing, and exposes original score cues with playback off until the visitor starts them. It is a private pre-production review artifact, not the production storyboard or spatial navigation. Actual Chrome verification covered the review gate, local image loading, source-note reveal, candidate/index comparison, user-controlled crop/reset, manual beat transition, silent-by-default score, reduced-motion handling and closing the review, with no page errors. Screenshot: [opening revision review](qa/opening-revisions-review.png). The production index continues to point to existing held images.

### Non-indexed context study · 2026-12-18 · w7-s5

Generated an empty, generic passenger-airliner diorama as an environment-only context study for the R15 cue “Airliner.” It does not show Savin, the president, a capture, damage, or an outcome, and it does not claim an exact aircraft or film set. Independent exact-image review found no flags, national symbols, logos, readable text, watermark, people, or event action; cockpit details remain interpretive. The image is preserved in the [non-indexed candidate package](held-candidates/non-indexed-20261218-c5/manifest.json); a separate local checkpoint is retained. Package dry-run and hash/image verification passed for one candidate. The image remains excluded from the art index and receives no event or panel coverage credit; source-direction, rights and founder approval remain pending.
