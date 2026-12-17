# Loreverse pre-production status

**HOLD. Founder approval pending.** The complete storyboard is not ready for production.

The [private production review](../../cinematic/production-review.html) links source records, held artwork, spatial evidence and camera contracts. The [opening overview](../../previs/opening-overview/index.html) combines three genuine spatial studies. The [live coverage report](LIVE_COVERAGE.json) and [event ledger](LIVE_EVENT_COVERAGE.json) distinguish stored evidence from approval.

## Gates

| Gate | Status | Remaining work |
|---|---|---|
| S0.1 | PARTIAL | Five archives, three source files and 86 inherited GLBs match the source lock. Source fidelity, rights and visual review remain open. |
| S0.2 | PARTIAL | 36 held desktop and mobile compositions and 107 tested review-shell routes. Screens 01–03 include a WebGL opening stage and entry choices. Screens 06–11 use available held world geometry, camera approach and responsive controls. Remaining cinematic transitions and screen approval remain open. |
| S0.3 | HOLD | 2,139 events and 6,417 panel slots indexed. 48 events have stored WebGL evidence. None approved. |
| S0.4 | HOLD | The 86 inherited models have structural identity checks. Source-specific visual improvement and full model review remain open. New editable studies are provisional. |
| S0.5 | PARTIAL | Opening overview and scoped scene cameras support interaction. Complete scene-specific choreography and transitions remain open. |
| S0.6 | PARTIAL | Private review tools and linked event records exist. Full approved visual and sound programme remains open. |
| S0.7 | HOLD | Scoped Chrome/WebGL, routing, hash and interaction checks passed. Independent visual review, rights and device performance remain open. |
| S0.8 | HOLD | Founder approval pending after the other gates pass. |

## Evidence limits

The current spatial studies do not meet the supplied reference quality. Geometry and browser captures demonstrate rendering and interaction only. Legacy 2D artwork and framing remain separately labeled. No captured frame establishes canonical location fidelity or permission to publish. No final website production or deployment is authorized.

The [candidate history audit](CANDIDATE_HISTORY_AUDIT.json) covers 71 scene IDs with saved images in the preserved held-candidate and checkpoint manifests. Seventy have one distinct saved image and one has two; none has five or more. This counts preserved files, not provider attempts, so unrecorded or failed generations cannot be inferred. Recent held scenes also reuse the same still across establish, approach and hold slots, which does not constitute three distinct shots. All candidates remain unapproved.

The unsupported Thor-expression cue for artifact-only event `w4-8` has been removed from the camera direction and all three generated storyboard cues. The candidate remains held and the other issues listed in the [scene direction audit](cinematic-qa/scene-direction-audit-20261217.md) remain open.

Event `w5-1` now has one source-linked circular-diorama reference candidate. Its training-ground layout and staging are explicitly interpretive because the source contract supplies no location or model. The review confirms no visible flag, national symbol, insignia, logo, readable text, or watermark. Direction now focuses on the protective cover and inert grenade, not a generic reaction. The candidate remains source-fidelity held and is not WebGL evidence.

The held visual batch now also includes `w5-4` (Erskine aftermath), `w5-5` (captive discovery), `w5-6` (prisoner rescue), `w5-7` (train fall), `w5-8` (cube handling), and `w5-9` (Schmidt disappears). Their generic interiors, silhouettes, train, cube staging, and disappearance treatment remain interpretive. Visual review found no visible flags, national symbols, insignia, logos, or readable text in these candidates. `w5-6`, `w5-8`, and `w5-9` have desktop/mobile browser captures; `w5-7` and `w5-9` are imported into the production review index and hash-verified. Source fidelity, rights, and founder approval remain on hold; these are still images, not WebGL evidence. Current audited coverage is 839 of 2,139 source events with image candidates; 1,300 have none, and zero panels are approved.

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
