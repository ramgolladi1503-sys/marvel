# LOREVERSE · The Visitor's Odyssey
## Master handoff to Codex — complete the visual pre-production programme
**Version:** S0-VISUAL-LOCK brief v1 · 15 December 2026  
**Status:** authorized private working assignment; visual approval still open  
**Repository:** `https://github.com/ramgolladi1503-sys/loreverse`  
**Known repository snapshot:** `3308fd4`, `feat/r3-glb-integration`  
**Recommended working branch:** `feat/preproduction-visual-lock` (verify actual HEAD first).

## 1. The owner's direction and failure history

Loreverse is an interactive cinematic universe, not a film wiki, a dashboard, a carousel of illustrations or a collection of orbitable toy objects. Treat the visitor as a camera operator moving through places and discovering historical relationships. The original build used crude primitives; the next build hid those problems behind concept images and parallax. Both were rejected. Real GLB geometry was then exported, integrated and browser-tested. That solved technical feasibility, not visual quality. The new priority is to finish the website-level visual storyboard **before** designing/building the final production frontend.

The division of creative output is deliberate:

| Layer | Meaning | What it must never be confused with |
|---|---|---|
| Reference/concept art | Proposed design and shot composition, original or rights-reviewed, with clear provenance | A rendered scene or completed model |
| High-fidelity screen design | Proposed composition of 3D view, controls, type, labels and states | Final implemented frontend |
| GLB/glTF model | Real editable mesh, transforms, materials, textures, optionally rig/animation | A single picture on a plane, CSS perspective, a video |
| WebGL previs capture | Actual browser output from the specified geometry, camera and scene state | AI-generated artwork or offline beauty render |
| Animatic | Executable camera, timing, state changes and visitor choices | A slide deck with fake interactivity |

Produce all the relevant layers and link them. A static image is useful as an art target, never as a replacement for a required navigable 3D world. Keep the existing archive reader as a secondary option.

## 2. Immutable inputs and authority hierarchy

The bundle contains exact previously delivered archives plus R5 reference documents. Run `prepare_inputs.py`. All expected files and SHA-256 hashes are in `INPUTS.json`. Open files directly, not just this summary. If your checkout is newer, compare changes and choose a documented merge strategy; do not force-reset or overwrite newer work.

| Source | Use |
|---|---|
| `reference/loreverse/AGENTS.md`, `README.md`, `docs/STATUS.md`, `docs/HANDOFF.md`, `docs/DIRECTION.md`, `docs/EVIDENCE.md` | Existing engineering contracts and branch checkpoint |
| `reference/loreverse/docs/DIRECTOR_VISION.md`, `CREATIVE_BIBLE.md`, `WORLD_DESIGN_BIBLE.md`, `INTERACTION_STORYBOARD.md`, `DECISION_LOG.md`, `VISUAL_ACCEPTANCE.md` | Original creative contracts, review rules, explicit decisions |
| `reference/loreverse/concept/floating-worlds.png`, `gateways.png`, `asgard.png` | Private art direction references, not cleared production textures |
| `reference/loreverse/docs/Marvel_Bible_V2.pdf` and source atlas in `reference/Loreverse_R7_R16/data/source_atlas.json` | Governing narrative scope, event IDs and source citations |
| `reference/R5_reference/DIRECTORS_BIBLE.md`, `scene_registry.json`, `LOREVERSE_Directors_Bible_R5.pdf` | Director's interpretation and draft model mapping |
| `reference/Loreverse_R6_Shooting/VISITORS_ODYSSEY.md`, `shooting_registry.json` | Shot instructions; 87 individual proposals, 2,052 rule-generated drafts |
| `reference/Loreverse_R7_R16/docs/PRODUCTION_BIBLE.md`, `README.md` | Pre-production work and explicit open gates |
| `reference/Loreverse_R7_R16/data/R7_*`, `R8_*`, `R9_*`, `R10_*`, `R11_pilot_shots.json`, `R15_*` | Geography, BOM, art, camera, interaction, state, sound, asset and event contracts |
| `reference/Loreverse_R7_R16/models/`, `audio/`, `qa/`, `source/`, `renderer.js`, `app.js`, `serve.py` | Existing actual 86 GLBs, seven ambient studies, pilot evidence, reproducible source/runtime |
| `reference/website_storyboard/website_storyboard_registry.json`, `panels/`, HTML and PDF | **Latest website-level UX/storyboard target:** 36 screen states and 8 mobile schematic studies; 205 title routes, 2,139 event routes |

Authority: source atlas controls IDs/order/source evidence; director and shooting books control proposed narration; S0 controls website screen flow; R7–R16 controls the latest technical/asset checkpoint. Original decisions still apply unless explicitly revised in `docs/DECISION_LOG.md`. Do not treat newer proposed design as canon, or older concept art as released assets. Reconcile disagreements in a decision record with impact and tests. Preserve original source bytes and source hashes. All new interpretations need their own fields and evidence labels.

## 3. Verified baseline versus work remaining

The supplied production validation and source registry describe 205 indexed titles (66 films/specials, 139 episodes), 2,139 event records (1,588 ordered recap beats, 551 companion observations), 731 character entries, 300 editorial variants/mantles, 7,849 credit rows, 1,383 source links, 50 cross-story connections. This is the indexed source scope, not an assertion of exhaustive Marvel canon. Event IDs are local editorial IDs, not timestamps; credits are not proof of scene appearance.

- S0: 36 screen states, 8 existing portrait schematic panels and 14 inherited pilot captures. S0 is a clickable storyboard, NOT the final live WebGL UI. Screen 35 is a device adaptation, not a mandatory sequential screen. Resolve unreachable optional states by explicit navigation contracts rather than forcing every screen into one linear route.
- R6: 87 individually authored direction proposals; 2,052 rule-generated direction drafts. All need review before lock. R8 defines 6,417 descriptive panels, NOT 6,417 actual images.
- R7: 326 raw location labels, 582 production place records; 1,479 records carry the explicit no-location label and 1,486 are unresolved or isolated artifact context in its geography analysis. These are not 582 verified unique places.
- Models: 86 inherited GLBs with 840,021 triangles; 80 earlier models preserved byte-for-byte, 6 new studies. Only 549 events have an inherited primary geometry study, 1,590 lack one. A prop or generic set is not a complete scene. Check variant, era, layout and geometry fit before reusing a model.
- R12: 14-shot Stark editorial pilot, with one optional location excursion not a source event. Real WebGL2 framebuffer tests passed on SwiftShader at reduced-motion end frames; entry/state tests separate. Earlier R3 Mac Metal measurement was about 2.5 seconds warm-up sample, not certification of the newer package. Full regression, collision, hardware timings and visual approval remain open. Two geometry comparison studies exist (New York portal state and Avengers compound); severed Bifrost is unbuilt.
- Existing rigs, facial likenesses, full animation and event-specific visual fidelity are not complete. The original ambient WAVs are auditions, not mixed runtime sound. No public deployment approved. Do not inherit a PASS beyond the exact revision, dimensions, tests and renderer in its evidence.

The generated work orders are deliberately initialized as TODO / review-required. They are not an asset-count inflation target. A single well-built set can serve many event shots; every reuse must have an explicit state and shot mapping. Resolve known gaps rather than generating endless redundant models.

## 4. Deliverables and execution schedule

### S0.1 — Freeze and audit the design/source contract

Create `docs/preproduction/STATUS.md`, `DECISIONS.md`, `ISSUES.md`, `COVERAGE.json`, `NEXT.md`, and an input-lock manifest. Reconcile 205 source title IDs, all event IDs, recap ordering, companion observations and all relationships against the atlas. Reconcile existing asset filenames, hashes, GLB headers, geometry/material/texture/animation presence, axes, local units and bounds. Do not delete prior assets. Enumerate all 36 screen states and every outgoing choice, including permission, cancel, back, unavailable, loading, still, keyboard, reset and device states. Document any S0 example route which needs context-sensitive return rather than a fixed destination. Establish one authoritative scene/screen/asset registry with stable identifiers; older registries remain read-only imports.

### S0.2 — High-fidelity website visual storyboard (all 36 screens)

For every screen in `screen_work_orders.json` and `SCREEN_PRODUCTION_BRIEFS.md`, produce a real design board at 1440×900 and 390×844 CSS px. Upgrade all 36 screens, not only the eight existing portrait studies. For the mobile-specific screen, provide a desktop adaptation/rationale and the actual portrait layout. Capture neutral, selected, hover/focus if appropriate, modal, loading, error, locked/unlocked, and after-action variants when needed. Every allowed edge in the registry gets a transition strip (start, change, hold) or an explicit no-motion state specification with source and destination design IDs. Back returns to saved context, not always a fixed screen. No invisible unreachable features: connect curated routes, journal and settings through a reviewed safe navigation design.

Create high-quality original reference artwork for scene-bearing screen designs and world/character/prop look development where needed. Use the approved brief and maintain a consistent environment between angles. Generated reference images must be clearly labeled `REFERENCE_ART` and record generator, prompt, date, rights/provenance, subject, scene ID, and intended use. If image generation is unavailable, use original 3D concept renders or design comps and record the tool limitation. Do not pretend to have used an unavailable service. Keep UI text editable and legible; do not burn fake UI into scenery. A polished composition may place UI over an art target during review, but the WebGL proof must use actual geometry. For UI-only states, use the exact reviewed neutral/stable backdrop and real controls rather than gratuitous artwork.

Preserve the original visual starting palette: space #07111E, gold route #E2B867, ivory #F4F0E6, focus #96E7CE; confirm against real scenes. Establish distinctive silhouettes, near/mid/far layers, practical light, controlled contrast, quiet navigation, one dominant motion, visible focus, accessible text. Opening trio: Asgard, Wakanda and 2012 Manhattan; additional realms and Earth geography follow from atlas, not generic substitute globes. Do not make a dense permanent dashboard. World renders should dominate, interface should be contextual and restrained.

**Deliver:** editable high-fidelity design source, PNG screen compositions, contact sheets, an annotated HTML review book, and `screen_manifest.json` linking original S0 IDs and edge specs to each artifact. Maintain revisions and compare old schematic, new target and actual previs side by side. No final frontend redesign before the visual contract is reviewed.

### S0.3 — Complete event-level visual storyboards

Use all 205 R6 chapters and all 2,139 event contracts. Work in title batches, preserve IDs. Review each source beat, its location and characters actually evidenced in that scene. The source often omits the location; consult the original Bible/source locator, record citation and evidence type, and mark ambiguity. Do not invent canonical timestamps, maps or causal links. If a record is narration/dialogue/relationship rather than a spatial scene, design an explicitly editorial scene with a source-linked object or relationship stage; never claim an unevidenced location. If unresolved, keep a visible blocker. Companion observations remain an optional parallel gallery, not chronological inserts.

For each event: individually write the director intent and visitor discovery; choose viewpoint, location/continuity/world state, composition and lighting; specify cast/props only when evidenced; specify eye/target/FOV, timing, easing, focal locator, entry/exit, collision envelope, interactive hotspot/permissions, after-action consequence, Back and sound. Produce the three actual visual storyboard panels (establish, approach/change, hold/discover) corresponding to the R8 structure. Reuse rendered frames only when composition, exact scene state and meaning genuinely match, with references. Label reference frames versus actual browser renders. For non-spatial UI/explanation beats, use a designed editorial panel and an explicit non-spatial rationale. A previously rule-generated record does not become individually authored merely by copying it into another JSON file.

**Deliver:** 205 title chapters with linked scene sheets, 2,139 per-event records, 6,417 visual panel slots fulfilled by actual reviewed images/compositions, source/evidence/status for each, a browsable storyboard book and event/asset/shot/capture mappings. Do not hide unbuilt items or count approved exceptions as finished 3D footage. The scope is all indexed records; final approval requires zero unexplained gaps.

### S0.4 — Master asset production and look development

Start from the 86 existing GLBs and R7 BOM. Re-audit every model; mark `REUSE_VERIFIED`, `UPGRADE_REQUIRED`, `NEW_REQUIRED`, `EDITORIAL_ONLY`, or `SOURCE_REVIEW_REQUIRED`. Group by true environment, continuity, world state and scale level; deduplicate only after review. Build the genuine 3D models, props, buildings, interiors, vehicles, characters/costume variants, effects and modular kits needed by S0.2/3. Use reproducible procedural geometry, Blender or other available local authoring tools; retain editable source (.blend when available, or generator/geometry source), exported GLB and texture files. No paid tool/service, GPU rental, or account dependency without explicit approval. No unlicensed extracted assets, copied soundtracks, film footage or actor scans. Concept art does not grant franchise rights.

Worlds must be spatially inspectable from at least two substantially different views. Model significant architecture, terrain, furniture, infrastructure, object seams, realistic proportions and distinct materials. Use detailed authored surface maps, roughness/metalness/normal, lighting and environmental effects; don't rely on more triangles alone. Use geometry for the actual landscape, skyline and interiors. Textures, sky environments and particles are appropriate supporting materials, not a substitute for the underlying scenery. Keep static props distinct from rigged characters and animation studies. Build reusable skeletons only when appropriate; maintain continuity-specific clothing/armour and appearance evidence. For nonspatial scenes, build only the necessary neutral editorial/inspection stage.

First calibration set (do not stop here):
- Asgard: world miniature, bridge/causeway, observatory, arrival and palace, intact and genuinely severed bridge variants; independently gated evacuation and later states. Compare physical geometry and safe navigation, no fake destruction overlay.
- Wakanda: distinguish valley/city, coast and later battlefield by geography, architecture, vegetation and material palette. Do not treat the coast comparison as continuous chronology.
- Manhattan: New York 2012 skyline and tower, street/arrival, portal-off/on variants. Original history and second visit independent; TVA and Loom independent gated destinations.
- Stark journey: cave, early device and armour, Malibu exterior and actual connected interior/workshop, robot arms, JARVIS volume, reactor variants and research apparatus; New York, Titan ruins, time-heist platform, compound intact/ruined and lakeside memorial. Titan is not the Earth final battlefield. The Statesman refugee ship, Sanctuary II and Benatar are separate assets with distinct interiors as needed.
- Earth and cosmic hierarchy: multiverse neutral navigation stage, actual orbitable Earth, realm/city/building/local scale transitions; editorial coordinates not astronomical facts. Use authored scale transforms and named entry locators. Where geometry cannot yet connect, use an intentional cut.

Each GLB must have unique asset/version ID, source path/hash, provenance, bounds, units, up/forward, pivot, scale, LOD plan, PBR maps, semantic locator list, collider/navigation mesh or explicit limitations, event IDs, state IDs, compatible shot IDs, geometry/render validation and preview paths. Include budget by asset type and scene, not a single polygon-count goal. Preserve old 86 checksums; register upgrades as new versions. Independently validate with a glTF validator when available and log warnings and remediation; also check finite buffers, valid indices, no severe degenerate faces, texture decode, materials, animation channels and valid named locators. Verify hashes and relative links. Ship no unnecessary duplicates of large binaries in Git; use existing repo strategy or document private artifact storage.

**Deliver:** complete versioned asset manifest, editable source and GLBs, per-asset turnaround sheet (front/side/rear/detail as appropriate), wireframe view, asset-to-event mapping, actual browser renders, and unresolved production queue. No model is ready merely because it exports.

### S0.5 — Executable shot choreography and world-state previs

Build on the R7–R16 native WebGL2 pilot and the R3 React/Three.js app as references. Prefer the existing lightweight renderer for fast local previs; use Three.js/R3F when it improves animation, PBR, raycasting or scene assembly. Document the decision and preserve story state separation. Do not write an unrelated third app for every new batch. A small reusable preview harness is authorized now; production frontend redesign is not.

Define an executable scene contract per shot: `sceneId`, `eventId` or explicitly editorial `screenId`, `titleGate`, `continuityId`, `worldStateId`, `assetInstances` (asset/version, transform, locator), camera keyframes (time, eye, target, fov, near/far, easing, optional lens/DOF), lighting, atmosphere, animation clips/markers, sound, interaction target and hit region, action graph, prefetch policy, fallback, return context, and provenance. Name all locators; validate coordinates after export. Ensure camera eye/target are finite, different, inside intended volume and do not intersect solid geometry; sample movement segments. Continuous camera movement must use shared coordinate transforms; cross-scale or unrelated sets cut intentionally after loading. Do not imply same-timeline travel for editorial jumps.

Implement a live WebGL previsualization that executes start/approach/hold frames, optional orbit, inspect, select objects (actual raycast or independently tested occlusion-aware anchors), Back, skip/cancel, reduced motion, same-coordinate state comparison, and story gating. Use a request/cancellation token so a late model load cannot override a cancelled journey. Store and restore selected object/realm, camera, history, scene state, title permissions and focus. Visitor controls advancement; no timed spoiler reveal. For every spatial event, render its assigned assets in the browser and capture the intended camera frames. For missing data, use a clearly marked neutral slate; a slate is a blocker, not final visual coverage. A genuine UI-only scene can reuse neutral geometry or be rendered as UI without claiming it is a 3D environment.

**Deliver:** playable storyboard/animatic covering all reviewed screens and mapped title/event routes, camera and state registries, recorded representative continuous journeys, individual per-shot WebGL PNGs, and actual framebuffer evidence. Also supply transitions not exercised in a single linear path.

### S0.6 — Assemble the complete pre-production review book

Produce one offline/private master HTML storyboard reader and a printable review edition if the PDF toolchain is available. Organize by opening, navigation, world arrival, story, discovery, people, artifacts, timelines, progress, recovery, mobile/settings; then 205 chapters and 2,139 event records. Every design board includes source screen/event IDs, shot direction, reference image, actual rendered counterpart (where spatial), model link/ID, interactions, before/after state, successor choices, issue status and revision. Provide a searchable asset browser, links from story → model → captured frames and from model → all uses. Mark proposed design versus actual output visually and in data. The reader is a full-spoiler private review tool; do not ship its data to visitors. Supply a concise director review contact sheet and real browser video/recording for the first complete journey and key alternative branches.

### S0.7 — Technical and artistic QA

Run the source checks specified in repo `AGENTS.md`: `python3 tools/check.py`, `python3 tools/check_journey.py`, plus React app lint/build/Vitest/Playwright where applicable. Run all applicable native preview tests. Check exact source ID sets and recap/observation separation, link integrity, data counts, manifest hash integrity, asset existence and validated locators. Test every screen, edge, route, title gate, return/cancel/back, accessibility and recovery; cover every event in an automated render/contract test, and review selected shot quality manually with independent visual reviewer. All applicable rows need evidence or a blocker, never assume pass.

**Browser WebGL path:** no dedicated GPU is required. On the existing Mac use hardware-accelerated Chrome/Safari if available. For Linux headless environments use an actual Chromium WebGL2 context with Xvfb and SwiftShader or Mesa/ANGLE (prior success); probe context and renderer, compile/link shader, load GLB with actual geometry/indices/materials/textures, issue draw calls, `gl.readPixels`, compare against clear-color baseline, check GL errors, capture screenshot and two materially different camera views. Confirm nonempty visible geometry, not just nonempty canvas. Browser versions may change flags; consult installed browser support if flags fail. Use `python3 serve.py 8766 --no-open` and existing `source/verify_pilot.py` / `source/verify_state_and_entry.py` from R7 package where applicable; the historical fixture relayed server bytes when loopback navigation was blocked. In-memory fixture tests are valid only for their documented scope. Try real localhost browser launch separately, record failure if policy prevents it. Native OpenGL draw or offline Blender render is supplemental, never sufficient for browser draw acceptance.

**Evidence:** per-run browser/version, backend/renderer, real device or software, viewport/DPR, motion setting, source/scene/asset hash, camera and animation frame, draw count, nonclear pixels, error code, screenshot, expected vs actual state and outcome. Verify geometry using orbit/multiple views/wireframe and asset buffers; preserve reference art separately. Do not claim hardware acceleration if software. Report software timings as software, not target device performance. Mac performance goals remain 60 FPS desktop/30 FPS mobile, 30-second warm and cold observations, frame p50/p95/p99, stalls, loading, memory estimate and context recovery; physical-device measurements are optional for private pre-production lock if unavailable, with NOT RUN and explicit later validation. No GPU procurement blocker. Do not use old R3 metrics to certify later scenes.

**Visual gate:** review landmark recognition without text, spatial depth and parallax from geometry, realistic proportions and distinctive silhouettes, materials and lighting, uncluttered framing, contrast/legibility, composition across device sizes, story comprehension and fidelity of historic state. Compare reference design with actual capture. Reject generic cylinders/boxes presented as finished art, toy environments, flat wallpaper, excessive permanent UI, impossible camera paths, unreadable focal points, fake cinematic footage and unrelated generic kits. Any failed criterion remains open. Capture screen reader/keyboard/touch/reduced motion, loading/GL context loss and explicit fallback, no automatic reveal. Spoilers absent from locked visible UI, accessible names, search, preview images and payloads; existing local server is not a public auth boundary. Do not publish spoiler-rich production registries.

### S0.8 — Lock the complete storyboard and sign off pre-production

Produce a coverage dashboard/report with separate counts for: source indexed, individually authored, visual panels, high-fidelity screens per device, edge/transition designs, models inventoried, genuine models built/validated, events with scene-appropriate geometry, event-level WebGL frame evidence, animation/interaction tests, creative approvals, unresolved source, blocker and approved exception. No aggregate percentage may hide missing production assets. Report 36/36 screen states and both device compositions, 205/205 paths, 2,139/2,139 source records, all applicable storyboard panels and required WebGL assets/frames, with actual proof rather than fabricated completion. Count approved non-spatial scenes separately from 3D renderable scenes. A source-blocked item remains open unless the founder explicitly accepts a narrowed scope. Every requirement links to exact file and evidence. Ask founder for final visual review of the compiled storyboard, not for permission to do each routine task. If visual or other applicable gates fail, keep pre-production in HOLD/IN_PROGRESS. No production build greenlight based on documentation alone.

## 5. Required output structure (proposed; integrate with repo conventions)

```
docs/preproduction/
  STATUS.md DECISIONS.md ISSUES.md NEXT.md COVERAGE.json
  FINAL_REVIEW.md SOURCE_LOCK.json ACCEPTANCE.json
  storyboard/ (HTML review book, visual review edition, contact sheets)
  screens/ (36 design briefs, desktop/mobile, edge transition strips)
  events/ (205 chapter indexes, 2,139 individually reviewed shot records)
  manifests/ (screen, event, shot, asset, locator, transition, rights, capture)
  qa/<run-id>/ (browser logs, screenshots, frame evidence, tests, timings)
app/ or dedicated private previs/ (reusable live WebGL storyboard player)
assets/preproduction/ (editable model source, versioned GLBs, textures, rigs)
  reference-art/ (original proposed art, prompt + provenance metadata)
  captures/ (actual WebGL renders, never mixed with reference art)
```

Large artifact storage may be external to Git but must be local/private, documented and reproducible with hashes. Keep input archives outside the repository unless the owner requests inclusion. Every produced file must be locatable. Provide a single final package that runs locally with clear instructions and no paid services.

## 6. Execution waves and checkpoint discipline

Do S0.1 first. Establish visual quality on the original opening trio, complete Asgard round trip and Stark pilot, plus a contrasting Titan exterior. Iterate against actual captures and original creative references until the quality gates pass. In parallel where feasible, process source and asset inventory work for remaining titles. Then execute S0.2–S0.7 across all screens and event waves; no restart, no unbounded design drift, no stopping after one demo. The existing R15 queue is the starting wave plan: A pilot source events; B opening worlds/branches; C Infinity Saga; D post-Endgame; E other screen continuities; F animated alternate histories; G remaining source review. Refine per dependencies and missing reusable sets. Every batch updates IDs, asset versions, evidence and known blockers, and leaves a runnable checkpoint.

At start verify `git status`, branch, latest commit and repository privacy. Work on separate branch, preserve clean baseline `3308fd4` or verified descendant. Do not overwrite user edits or other agents' work; stop destructive operations, use isolated branch/worktree. Never force-push, merge into main, deploy, grant access, commit credentials or expose private assets. Local commits per validated batch are expected. Push private branch only if owner authorization and connectivity are established; otherwise give SHA/patch/archive. No background delivery promises. At each interruption/budget boundary, record current SHA, completed IDs, file paths, changed asset hashes, tests with outcomes, exact blockers and next smallest executable step in `NEXT.md`. Resume from this checkpoint instead of re-planning from chat history.

## 7. Rights, scope and approvals

The repository credits certain Wikipedia/TVmaze data under CC BY-SA where applicable, records TMDB attribution and says it makes no licence claim over Marvel characters, screen images or unrelated third-party data. The design is for private production. Original geometry and audio do not automatically confer underlying franchise rights. Continue private modelling/design; do not publish or commercialize until separate qualified rights review and owner approval. Avoid unlicensed third-party footage, game rips, actor scans, official soundtrack or extracted assets. Log reference provenance, asset origin, licence terms and restrictions; preserve attribution. No external sharing or deployment. Keep narrative content and the reusable technology layer separate so other universes can reuse the engine later.

**Completion rule:** This assignment is done only when the founder can inspect the complete high-fidelity website storyboard, all title-level visual storyboards, linked real 3D asset requirements and live WebGL previews, and understand exactly how the final site will feel and behave. A written plan, screenshot-only mockup, toy scene, 205 catalogue links or passing lint is not completion. If not achievable in the current execution window, deliver real partial outputs and exact resumable backlog; do not fabricate completion or delegate to Antigravity.
