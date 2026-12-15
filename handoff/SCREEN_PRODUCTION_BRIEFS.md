# Screen production briefs · S0 visual lock

Derived from the supplied S0 registry. Existing visual, camera, visitor action, result, and choices below are preserved verbatim. Additional model suggestions and acceptance work are **proposed production tasks**, not current completed assets. All 36 screens require high-fidelity desktop and mobile compositions; all transitions need an explicit storyboard. UI-only screens may reuse a stable scene and need no separate GLB.

## 01 — Out of darkness
**Sequence:** Arrival · **Existing schematic:** `panels/01.svg`

- Visual: Black canvas; a distant gold line and small star field emerge. No information wall.
- Camera: 0–4s, fade in; no compulsory camera sweep.
- Visitor: Enter or Skip intro.
- Result: Neutral orientation; no spoiler content.
- Controls: Skip intro · Sound off · Reduce motion
- Choices: Enter → 02; Skip intro → 03
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: neutral star stage; illuminated route geometry
- Existing candidate GLBs: `universe_stage`
- Production task: Build neutral live opening, with safe skip and reduced-motion still.
- Deliver: `screens/01/desktop.png`, `screens/01/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 02 — The universe takes shape
**Sequence:** Arrival · **Existing schematic:** `panels/02.svg`

- Visual: A few distant geometric realms appear on a neutral star stage. Loreverse wordmark briefly appears.
- Camera: 4–8s, slow pullback to a stable wide shot.
- Visitor: Continue, or skip immediately.
- Result: Open the visitor entry choices.
- Controls: Continue · Skip
- Choices: Continue → 03; Skip → 03
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: opening trio as recognizable 3D silhouettes
- Existing candidate GLBs: `universe_stage`, `asgard`, `wakanda`, `new_york_2012`
- Production task: Create spoiler-safe neutral variants if existing state reveals plot; separate silhouettes.
- Deliver: `screens/02/desktop.png`, `screens/02/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 03 — Where did you leave off?
**Sequence:** Arrival · **Existing schematic:** `panels/03.svg`

- Visual: Quiet universe in background; centered question with four entry routes.
- Camera: Camera stops; no movement while deciding.
- Visitor: Choose Start fresh, After Endgame, Select watched titles, or Explore without spoilers.
- Result: Set a route preference, not blanket consent.
- Controls: Start fresh · After Endgame · Watched titles · Explore safely
- Choices: Start fresh → 06; After Endgame → 04; Select watched titles → 04; Explore safely → 06
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: reuse neutral stage; four route choices
- Existing candidate GLBs: `universe_stage`
- Production task: No additional environment; focus on hierarchy and choice clarity.
- Deliver: `screens/03/desktop.png`, `screens/03/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 04 — Title permissions
**Sequence:** Arrival · **Existing schematic:** `panels/04.svg`

- Visual: Compact overlay of source titles with safe labels, checkboxes, count and cancel.
- Camera: Hold neutral background.
- Visitor: Grant individual title permissions; presets must show reviewable titles.
- Result: Save explicit permissions locally; no locked content fetch before consent.
- Controls: Apply · Cancel
- Choices: Apply → 06; Cancel → 03
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: neutral backdrop and title consent UI
- Existing candidate GLBs: `universe_stage`
- Production task: No destination previews before permission; safe title labels.
- Deliver: `screens/04/desktop.png`, `screens/04/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 05 — Resume your journey
**Sequence:** Arrival · **Existing schematic:** `panels/05.svg`

- Visual: A small saved-location card on neutral canvas; title label only if permitted.
- Camera: Hold; restore only after visitor chooses.
- Visitor: Resume, start over, or clear progress.
- Result: Restore prior permitted route, camera and scene; Reset requires confirmation.
- Controls: Resume · Start over · Clear
- Choices: Resume → 16; Start over → 03; Clear progress → 36
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: saved neutral or permitted scene thumbnail
- Existing candidate GLBs: `universe_stage`
- Production task: Restore context and pose, no unpermitted snapshot.
- Deliver: `screens/05/desktop.png`, `screens/05/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 06 — The atlas hub
**Sequence:** Universe · **Existing schematic:** `panels/06.svg`

- Visual: Full-screen 3D editorial multiverse: Earth, Asgard, Titan, TVA and other domains; minimal chrome.
- Camera: Slow orbit only on request; focus on selection.
- Visitor: Select a world, browse stories, follow character or artifact.
- Result: Switch exploration mode without destroying history.
- Controls: Map · Stories · Characters · Artifacts · Search
- Choices: Earth → 08; Other realms → 07; Stories → 12; Characters → 22; Artifacts → 24; Search → 26; Resume → 05
- Source note: R7 geography roots; positions editorial, not astronomical
- Proposed 3D/UI requirement: multiverse atlas with geometry and routes
- Existing candidate GLBs: `universe_stage`, `asgard`, `wakanda`, `new_york_2012`, `titan`, `tva`
- Production task: Build neutral Earth globe and realm nodes; no spoilers in visible models. Route curves actual geometry.
- Deliver: `screens/06/desktop.png`, `screens/06/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 07 — Choose a cosmic realm
**Sequence:** Universe · **Existing schematic:** `panels/07.svg`

- Visual: Focus a realm with name and safe route preview; neighbouring realms dim without vanishing.
- Camera: Ease to selected node, then wait.
- Visitor: Choose Asgard, Titan, TVA or another indexed domain.
- Result: Open world-level preview; no automatic story reveal.
- Controls: Enter realm · Back · Map
- Choices: Enter realm → 09; TVA / timelines → 25; Back to map → 06
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: focused cosmic realm and approach anchor
- Existing candidate GLBs: `asgard`, `titan`, `tva`, `knowhere`, `xandar`, `sakaar`
- Production task: Curated realm variants; verify pivots, route target and safe thumbnails.
- Deliver: `screens/07/desktop.png`, `screens/07/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 08 — Earth and its regions
**Sequence:** Spatial travel · **Existing schematic:** `panels/08.svg`

- Visual: Earth fills the left/centre; selectable location anchors for New York, Malibu, Wakanda, compound.
- Camera: Approach planet; stable overview with optional orbit.
- Visitor: Select a region or city.
- Result: Display a safe world preview.
- Controls: Orbit · World labels · Back
- Choices: Malibu / New York / Wakanda → 09; Back → 06
- Source note: L1 Earth; named places from R7, editorial placement only
- Proposed 3D/UI requirement: Earth globe, geographic nodes and city-level transitions
- Existing candidate GLBs: `malibu_house`, `new_york_2012`, `wakanda`, `avengers_compound`
- Production task: New orbitable Earth and scale hierarchy; geography positions editorial where uncertain.
- Deliver: `screens/08/desktop.png`, `screens/08/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 09 — A world before entering
**Sequence:** Spatial travel · **Existing schematic:** `panels/09.svg`

- Visual: Large orbitable location silhouette; side strip with name, available histories and visit button.
- Camera: Orbit slowly, focus landmark on selection.
- Visitor: Enter, choose historical state, or return.
- Result: Load permitted location assets; no state change until explicit selection.
- Controls: Enter · Histories · Back
- Choices: Enter → 10; Choose history → 12; Back → 06
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: world miniature and historical state selector
- Existing candidate GLBs: `asgard`, `wakanda`, `new_york_2012`, `malibu_house`, `titan`
- Production task: Distinct landmark details and entry locator, inspect all relevant worlds.
- Deliver: `screens/09/desktop.png`, `screens/09/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 10 — Threshold crossing
**Sequence:** Spatial travel · **Existing schematic:** `panels/10.svg`

- Visual: Full-frame approach along a gateway or safe camera rail; destination fills the frame.
- Camera: 3–6s proposed; use cut-after-ready if transforms are unverified.
- Visitor: Skip movement or cancel.
- Result: Arrive only when destination loads; cancel restores prior pose.
- Controls: Skip · Cancel
- Choices: Arrive → 11; Cancel → 09; Loading / error → 31
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: gateway and entry rail
- Existing candidate GLBs: `bifrost_observatory`, `asgard`, `portal_ring`
- Production task: Build threshold geometry; continuous only if transforms agree; cancel mid-flight.
- Deliver: `screens/10/desktop.png`, `screens/10/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 11 — Arrival: explore the place
**Sequence:** Spatial travel · **Existing schematic:** `panels/11.svg`

- Visual: Eye-level scene; three discreet physical hotspots, small place breadcrumb, bottom controls.
- Camera: Stop at safe anchor; drag to inspect.
- Visitor: Pick landmark, interior doorway or scene entry.
- Result: Open an object or story; do not require a story to explore available neutral geometry.
- Controls: Inspect · Story · Map · Back
- Choices: Inspect object → 17; Start story → 13; Interior / room → 15; Map → 06
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: eye-level world arrival and physical hotspots
- Existing candidate GLBs: `asgard`, `wakanda`, `new_york_2012`, `stark_workshop`
- Production task: Build actual entry/interior geometry and occlusion-aware locators; no toy scale.
- Deliver: `screens/11/desktop.png`, `screens/11/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 12 — The source story library
**Sequence:** Story mode · **Existing schematic:** `panels/12.svg`

- Visual: Searchable list of 205 films, specials and episodes; filters and progress, no future plot summaries.
- Camera: Static UI with subdued stage.
- Visitor: Select a title or filter by watched status.
- Result: Gate title before retrieving its scene details.
- Controls: Filter · Search · Back
- Choices: Select title → 13; Search → 26; Back → 06
- Source note: 205 source units; use source order, not invented chronology
- Proposed 3D/UI requirement: safe story library UI
- Existing candidate GLBs: `universe_stage`
- Production task: Neutral backdrop; 205 safe labels; no locked payloads.
- Deliver: `screens/12/desktop.png`, `screens/12/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 13 — Story route preview
**Sequence:** Story mode · **Existing schematic:** `panels/13.svg`

- Visual: Title card with ordered beats shown as neutral numbered stops; observations separate.
- Camera: No camera motion until Start.
- Visitor: Start, resume or open companion observations.
- Result: If locked, go through title-specific permission; otherwise load first permitted stop.
- Controls: Start · Resume · Companion views
- Choices: Start / resume → 14; Companion observations → 21; Back → 12
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: title route preview and observation branch
- Existing candidate GLBs: `universe_stage`
- Production task: Neutral numbered path; permitted thumbnails only.
- Deliver: `screens/13/desktop.png`, `screens/13/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 14 — Spoiler gate
**Sequence:** Story mode · **Existing schematic:** `panels/14.svg`

- Visual: Neutral confirmation overlay; destination title safe label and clear Continue / Cancel.
- Camera: Freeze outgoing scene and suppress destination preview.
- Visitor: Allow this title or cancel.
- Result: Continue fetches only approved payload; cancel restores exact prior context.
- Controls: Allow this title · Cancel
- Choices: Allow → 15; Cancel / restore → 13
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: spoiler gate over frozen outgoing state
- Existing candidate GLBs: Reuse saved/neutral permitted scene; no distinct GLB required for this UI state.
- Production task: No new destination geometry or preview; test exact restore.
- Deliver: `screens/14/desktop.png`, `screens/14/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 15 — Establish the scene
**Sequence:** Story mode · **Existing schematic:** `panels/15.svg`

- Visual: Full-screen environment, small location/date label where evidenced, one visual focal point.
- Camera: Execute reviewed establish frame; otherwise show neutral slate.
- Visitor: Play camera or inspect independently.
- Result: Load scene set, state, props and locator; incomplete scenes cannot masquerade as final.
- Controls: Play · Orbit · Back
- Choices: Play shot → 16; Inspect → 17; Unavailable geometry → 32
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: scene-specific establish frame
- Existing candidate GLBs: `afghanistan_cave`, `stark_workshop`, `titan`, `avengers_compound_ruined`
- Production task: All 2,139 events governed by event work orders; samples are not entire set.
- Deliver: `screens/15/desktop.png`, `screens/15/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 16 — Directed scene movement
**Sequence:** Story mode · **Existing schematic:** `panels/16.svg`

- Visual: Camera travels toward a physical focal point; overlay reduced to progress and pause.
- Camera: Execute R9 rail; allow skip and reduced-motion end frame.
- Visitor: Pause, skip or complete camera move.
- Result: Stop and wait for explicit visitor action; never auto-reveal.
- Controls: Pause · Replay · Skip · Back
- Choices: Discover → 17; Next story beat → 19; Back → 33
- Source note: R11 14 pilot camera sequences measured in local model units
- Proposed 3D/UI requirement: live authored shot camera rail
- Existing candidate GLBs: `afghanistan_cave`, `stark_workshop`, `malibu_house`, `titan`
- Production task: Executable R11 pilot first, then all spatial event rails; no collisions.
- Deliver: `screens/16/desktop.png`, `screens/16/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 17 — Inspect an object
**Sequence:** Discovery · **Existing schematic:** `panels/17.svg`

- Visual: Isolated visual focus on artifact with world still visible; contextual panel on edge.
- Camera: Small local dolly or turntable; never through geometry.
- Visitor: Select object, inspect meaning or open relationships.
- Result: Show permitted facts and links; close restores original camera.
- Controls: Close · Connections · Evidence
- Choices: Reveal significance → 18; Artifact history → 24; Evidence → 28; Close → 16
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: physical object pick and inspect
- Existing candidate GLBs: `arc_reactor`, `early_electromagnet`, `tesseract`, `mjolnir`, `jarvis_interface`
- Production task: Add named instance locators, separate object orbit and restoration.
- Deliver: `screens/17/desktop.png`, `screens/17/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 18 — Historical consequence
**Sequence:** Discovery · **Existing schematic:** `panels/18.svg`

- Visual: Same landmark framed in before/after views; slider or toggle with distinct state labels.
- Camera: Lock comparable camera pose; cut between verified states.
- Visitor: Choose before or after; only reveal allowed title.
- Result: Show history, not player-created outcome; if missing state show explicit gap.
- Controls: Before · After · Next
- Choices: Next → 19; Related timeline → 25; Back → 17
- Source note: R10 state pairs: New York and compound studies; severed Bifrost unbuilt
- Proposed 3D/UI requirement: same-camera historical state comparisons
- Existing candidate GLBs: `new_york_portal_off`, `new_york_2012`, `avengers_compound`, `avengers_compound_ruined`, `asgard`
- Production task: Severed Bifrost missing; build geometry. Verify common coordinate frames.
- Deliver: `screens/18/desktop.png`, `screens/18/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 19 — Advance the story
**Sequence:** Story mode · **Existing schematic:** `panels/19.svg`

- Visual: A thin bottom sequence rail reveals previous/current/next permitted beats; environment remains visible.
- Camera: Hold until next choice, then same-set rail or intentional cut.
- Visitor: Next, previous, or branch.
- Result: Preserve recap ordering and keep observations distinct.
- Controls: Previous · Next · Connections
- Choices: Next scene → 15; Related story → 20; Previous → 33; Finish chapter → 29
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: contextual sequence rail overlay on current world
- Existing candidate GLBs: Reuse saved/neutral permitted scene; no distinct GLB required for this UI state.
- Production task: Reuse currently permitted event scene. Do not preload next locked title.
- Deliver: `screens/19/desktop.png`, `screens/19/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 20 — Follow a relationship
**Sequence:** Discovery · **Existing schematic:** `panels/20.svg`

- Visual: Current event in center; explicit labelled connections to other records, locked targets masked.
- Camera: Pull out to an editorial node view; not a geographic flight.
- Visitor: Pick a related event or stay.
- Result: Explain relationship if both titles permitted; otherwise gate without disclosing outcome.
- Controls: Follow · Stay
- Choices: Follow connection → 14; Stay → 19
- Source note: 50 source cross-story connections; 1,383 source links
- Proposed 3D/UI requirement: editorial relationship graph on neutral stage
- Existing candidate GLBs: `universe_stage`, `timeline_tree`
- Production task: New labeled graph nodes/edges as live geometry or accessible editable UI; no geographic interpretation.
- Deliver: `screens/20/desktop.png`, `screens/20/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 21 — Companion observations
**Sequence:** Story mode · **Existing schematic:** `panels/21.svg`

- Visual: Separate gallery/list of supplementary scene observations, not inserted into recap chronology.
- Camera: Hold, then intentional cut to selected observation.
- Visitor: Open an observation or return to ordered story.
- Result: Show source-linked observation with its own permission and scene status.
- Controls: Open · Back to story
- Choices: Open observation → 15; Back to story → 13
- Source note: 551 observations separate from 1,588 ordered recap beats
- Proposed 3D/UI requirement: companion observation gallery
- Existing candidate GLBs: Reuse saved/neutral permitted scene; no distinct GLB required for this UI state.
- Production task: Use each approved observation render or neutral label; never insert into recap.
- Deliver: `screens/21/desktop.png`, `screens/21/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 22 — Choose a character
**Sequence:** Character mode · **Existing schematic:** `panels/22.svg`

- Visual: Searchable cast/character index; no actor scans or unapproved likenesses; abstract silhouette studies.
- Camera: Static browse; focus selected record.
- Visitor: Select character or filter by title.
- Result: Open character journey; appearances need source evidence.
- Controls: Search · Filter · Back
- Choices: Choose character → 23; Back → 06
- Source note: 731 character entries; 300 versions and related mantles
- Proposed 3D/UI requirement: character browse and selected silhouette
- Existing candidate GLBs: Reuse saved/neutral permitted scene; no distinct GLB required for this UI state.
- Production task: Create original character studies only when appropriate; no actor scans, no false cast presence.
- Deliver: `screens/22/desktop.png`, `screens/22/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 23 — Character journey & variants
**Sequence:** Character mode · **Existing schematic:** `panels/23.svg`

- Visual: Character node with separate variant and event strands; allowed event nodes only.
- Camera: Zoom into selected variant; retain original timeline context.
- Visitor: Select a variant, appearance or related person.
- Result: Gate linked event; never merge alternate histories by name.
- Controls: Variants · Appearances · Back
- Choices: Visit event → 14; Related person → 22; Back → 06
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: variant graph and character focus
- Existing candidate GLBs: `timeline_tree`
- Production task: Build character/costume rigs or editorial studies per scene evidence; keep variant IDs distinct.
- Deliver: `screens/23/desktop.png`, `screens/23/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 24 — The artifact atlas
**Sequence:** Artifact mode · **Existing schematic:** `panels/24.svg`

- Visual: Orbitable artifact (e.g. arc reactor or Tesseract study) and a compact history rail.
- Camera: Local 360° inspection; optional focus on history node.
- Visitor: Select a permitted historical association.
- Result: Jump to event only after title permission; not implied physical travel.
- Controls: Inspect · History · Back
- Choices: Follow history → 14; Compare timelines → 25; Back → 06
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: orbitable artifact and historical links
- Existing candidate GLBs: `arc_reactor`, `tesseract`, `mjolnir`, `captain_shield`, `infinity_gauntlet`, `eye_of_agamotto`
- Production task: Detailed artifact geometry; link exact historical versions, gate title transitions.
- Deliver: `screens/24/desktop.png`, `screens/24/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 25 — Parallel histories
**Sequence:** Timeline mode · **Existing schematic:** `panels/25.svg`

- Visual: Two or more clearly labeled independent continuity rails; no unlabeled merged chronology.
- Camera: Move laterally between timeline lanes, then intentional transition.
- Visitor: Select source history; compare where supported.
- Result: Keep original and alternate events isolated; gate separately.
- Controls: Select branch · Compare · Back
- Choices: Enter branch → 14; Back → 06
- Source note: New York original vs second visit; TVA and Loom links per R6
- Proposed 3D/UI requirement: parallel timeline rails and gated worlds
- Existing candidate GLBs: `timeline_tree`, `tva`, `temporal_loom`, `new_york_2012`, `statesman`
- Production task: Separate original and second-visit routes; no inferred shared memories; geometry rails.
- Deliver: `screens/25/desktop.png`, `screens/25/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 26 — Universal search
**Sequence:** Discovery · **Existing schematic:** `panels/26.svg`

- Visual: Full-width search overlay with tabs for stories, places, people and objects; safe labels only.
- Camera: Freeze and dim current scene.
- Visitor: Enter query and select a result.
- Result: Route by result type, respecting permission and availability.
- Controls: Search · Filters · Close
- Choices: Story result → 13; Place result → 09; Character result → 23; Artifact result → 24; Close → 33
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: search overlay above saved state
- Existing candidate GLBs: Reuse saved/neutral permitted scene; no distinct GLB required for this UI state.
- Production task: No new model; accessible safe result states, restore context.
- Deliver: `screens/26/desktop.png`, `screens/26/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 27 — Curated routes
**Sequence:** Discovery · **Existing schematic:** `panels/27.svg`

- Visual: Editorial journeys grouped by theme, with estimated stop counts and permitted route names.
- Camera: Neutral stage; no automatic travel.
- Visitor: Choose Stark, Asgard, Loki or another reviewed route.
- Result: Enter first allowed stop; missing stops remain explicit.
- Controls: Start route · Back
- Choices: Start route → 13; Back → 06
- Source note: R6 curated routes; R11 Stark has 14 tested blocking stops
- Proposed 3D/UI requirement: curated route cards and safe preview
- Existing candidate GLBs: `universe_stage`
- Production task: Link approved Stark, Asgard, Loki and other R6 routes; no lock bypass.
- Deliver: `screens/27/desktop.png`, `screens/27/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 28 — Source and evidence
**Sequence:** Discovery · **Existing schematic:** `panels/28.svg`

- Visual: Compact source sheet layered over scene; event ID, source link, evidence status, model-study disclosure.
- Camera: Pause camera; no visual distraction.
- Visitor: Inspect evidence or close.
- Result: Keep source facts distinct from proposed staging and model interpretation.
- Controls: Open source · Close
- Choices: Close → 17; Back to scene → 16
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: source/evidence sheet over current scene
- Existing candidate GLBs: Reuse saved/neutral permitted scene; no distinct GLB required for this UI state.
- Production task: No new model; distinguish evidence vs proposed interpretation.
- Deliver: `screens/28/desktop.png`, `screens/28/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 29 — Chapter completion
**Sequence:** Return · **Existing schematic:** `panels/29.svg`

- Visual: Quiet final frame and progress summary; related journeys are safe labels, not spoilers.
- Camera: Hold; fade only on choice.
- Visitor: Continue, choose related route or return to atlas.
- Result: Save completed permitted stops; never autoplay next title.
- Controls: Explore related · Atlas · Replay
- Choices: Related route → 27; Atlas → 06; Replay → 13
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: chapter completion hold and safe exit
- Existing candidate GLBs: Reuse saved/neutral permitted scene; no distinct GLB required for this UI state.
- Production task: Reuse actual final permitted frame, no premature next reveal.
- Deliver: `screens/29/desktop.png`, `screens/29/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 30 — Journey journal
**Sequence:** Return · **Existing schematic:** `panels/30.svg`

- Visual: Recent permitted scenes, bookmarks and saved routes.
- Camera: Static panel; no scene fetch until chosen.
- Visitor: Resume, bookmark or remove saved visit.
- Result: Restore saved permitted event and camera when valid.
- Controls: Resume · Remove · Map
- Choices: Resume → 05; Map → 06; Settings → 36
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: journal and progress UI
- Existing candidate GLBs: Reuse saved/neutral permitted scene; no distinct GLB required for this UI state.
- Production task: Permitted saved frame or neutral placeholder; check reset and bookmark state.
- Deliver: `screens/30/desktop.png`, `screens/30/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 31 — Loading and recovery
**Sequence:** Resilience · **Existing schematic:** `panels/31.svg`

- Visual: Stable outgoing scene or neutral progress indicator; no decorative fake geometry.
- Camera: Hold last safe camera; cancel pending request.
- Visitor: Retry, cancel, choose low detail.
- Result: Resume only if request is current; dispose stale resources.
- Controls: Retry · Cancel · Low detail
- Choices: Retry → 10; Cancel → 33; Low detail / fallback → 34
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: loading/recovery
- Existing candidate GLBs: Reuse saved/neutral permitted scene; no distinct GLB required for this UI state.
- Production task: Stable outgoing scene or neutral indicator, no false destination drawing.
- Deliver: `screens/31/desktop.png`, `screens/31/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 32 — Unbuilt or unverified scene
**Sequence:** Resilience · **Existing schematic:** `panels/32.svg`

- Visual: Neutral slate: scene not produced yet; explicit status; optional permitted source description.
- Camera: No fake fly-through or generic model presented as exact set.
- Visitor: Read permitted source, skip to another available event, or report gap.
- Result: Preserve story route and truthful status.
- Controls: Read source · Next · Back
- Choices: Evidence → 28; Next → 19; Back → 33
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: explicit missing geometry slate
- Existing candidate GLBs: Reuse saved/neutral permitted scene; no distinct GLB required for this UI state.
- Production task: Design clear unbuilt state. Count as recovery UI, not completed event geometry.
- Deliver: `screens/32/desktop.png`, `screens/32/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 33 — Backtrack with continuity
**Sequence:** Return · **Existing schematic:** `panels/33.svg`

- Visual: Previous location breadcrumb and restored camera framing; no forced reset to home.
- Camera: Return to exact saved camera if valid; otherwise labelled safe cut.
- Visitor: Back, forward where available, or atlas.
- Result: Restore title, state, camera, and prior focus; cancel stale loads.
- Controls: Back · Atlas · Journal
- Choices: Restored scene → 16; Atlas → 06; Journal → 30
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: backtracking and restored camera
- Existing candidate GLBs: Reuse saved/neutral permitted scene; no distinct GLB required for this UI state.
- Production task: Reuse saved actual scene, snapshot test before and after return.
- Deliver: `screens/33/desktop.png`, `screens/33/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 34 — Still / low-motion mode
**Sequence:** Resilience · **Existing schematic:** `panels/34.svg`

- Visual: Accessible still study or text-only source view explicitly labeled; no claim of live 3D.
- Camera: No forced motion.
- Visitor: Continue, try WebGL again, or use keyboard navigation.
- Result: Respect low-motion and device constraints while preserving story access.
- Controls: Continue · Try 3D · Settings
- Choices: Continue → 15; Try 3D → 31; Settings → 36
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: explicit still/text fallback
- Existing candidate GLBs: Reuse saved/neutral permitted scene; no distinct GLB required for this UI state.
- Production task: Use a verified permitted render labeled STILL; accessible alternate path, no live 3D claim.
- Deliver: `screens/34/desktop.png`, `screens/34/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 35 — Mobile exploration
**Sequence:** Resilience · **Existing schematic:** `panels/35.svg`

- Visual: Full-height canvas, thumb-friendly bottom sheet, one focused realm, no desktop panel wall.
- Camera: Shorter optional motion; drag orbit, pinch zoom; no gesture-only actions.
- Visitor: Tap object, open bottom sheet, or navigate via buttons.
- Result: Same state machine and gates; adapt layout, not narrative.
- Controls: Map · Inspect · Next · Back
- Choices: Inspect → 17; Next → 19; Map → 06
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: portrait adaptation of actual scene
- Existing candidate GLBs: `universe_stage`, `asgard`, `stark_workshop`
- Production task: One focused realm, reachable controls, touch and bottom sheet; no forced separate route.
- Deliver: `screens/35/desktop.png`, `screens/35/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.

## 36 — Settings and end of visit
**Sequence:** Return · **Existing schematic:** `panels/36.svg`

- Visual: Neutral settings screen: motion, sound, detail, permissions, local progress and credits.
- Camera: Static, return to previous position on close.
- Visitor: Change preference, review permissions, or confirm reset.
- Result: Revoking title clears inaccessible data; no silent reset or autoplay.
- Controls: Save · Close · Reset confirmation
- Choices: Save / close → 33; Return to entry → 03; Map → 06
- Source note: No special S0 source note; use relevant event/UX contract.
- Proposed 3D/UI requirement: settings, permission review and reset
- Existing candidate GLBs: Reuse saved/neutral permitted scene; no distinct GLB required for this UI state.
- Production task: No new model; confirm reset, motion/sound/detail controls and credits.
- Deliver: `screens/36/desktop.png`, `screens/36/mobile.png`, outgoing transition strips or no-motion specs, scene contract and actual WebGL evidence for spatial views.
- Status: TODO; visual approval pending.
