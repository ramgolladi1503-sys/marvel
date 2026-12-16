# Cinematic review · unresolved

The active review uses 2D diorama artwork. See `CINEMATIC_COVERAGE.json` for the current counts and `CINEMATIC_STORYBOARD.json` for every source-linked slot.

- Most source events still lack reviewed diorama artwork. Generate the next source-specific scene from the event contract, inspect it for flags and visual fidelity, then record its provenance and seal its hash.
- A single image reused across establish, approach and hold is a framing proposal. Independent shots remain unbuilt.
- Some candidate images use an upright circular frame. These need horizontal cutaway revisions to match the reference.
- Screen compositions and transition strips remain proposals. Several interface states use editorial placeholders and require individual design review.
- The Peter asks Strange for help study (w27-2) has no approved circular replacement. The image tool rejected the attempted generation. Keep that slot unbuilt until a permissible source-grounded concept is available.
- Flag review checks the exact reviewed image bytes. It does not establish story accuracy, visual approval or rights clearance.
- The Vision scene w11-s7 remains unbuilt after an inaccurate output was rejected and a regeneration was blocked by the image tool. Do not use the rejected output.
- Founder approval remains pending. No final website release is authorized by this package.
- Generated source images are below 8K. `cinematic-qa/art-audit.json` records dimensions for its historical audit subset. The available image generator did not produce native 8K files. Upscaling would change dimensions without adding verified detail. Bulk 8K derivatives would need a storage plan.

See `cinematic/blocked-scenes.json` for the current restricted or tool-blocked scene list. Any later candidate requires source and visual review.

## Current evidence and blockers

- The panel compositor produces real WebP crops and links them to the source
  still and storyboard slots. See `cinematic-panels/manifest.json` and
  `cinematic-qa/panel-integrity.json`. The latest coverage rebuild
  records 792 illustrated events, 831 held image files, 1,347 events without
  indexed art, 2,376 framing crops, and zero approved panels. The crops do not
  provide independent camera viewpoints. No independent shots are approved.
  The Stark opening trio has bounded 2D crop proposals in
  `cinematic/pilot_camera.json`; they animate one still and do not represent
  spatial exploration. Those images remain on source-fidelity hold.
- Review notes cover a subset of eligible event-image pairs. All 792 illustrated
  events remain on source-fidelity hold. Some prior reviews used thumbnails.
  See `ART_REVIEW_PROGRESS.md` for the current note counts. None establishes
  founder approval.
  The atlas excludes held images and the private panel desk retains them.
- Individual camera and sound proposals are stored in the
  STARK, WORLD and WHAT scene-direction files. They remain review-required.
  Where a verified visual focus is absent, the director preview holds the
  full image. Proposed audio is opt-in.
- The first four Westview episodes retain their individually authored
  direction and explicit visual gaps. Other scenes use proposals where
  available and a generated fallback elsewhere.
- The four-hour submission target was missed. Image generation previously reached a usage
  limit until 2026-12-16 05:10 UTC. Several tool
  safety rejections remain unbuilt and were not retried. See `NEXT.md` for the
  next bounded batch and current coverage.
- The original genuine-3D/WebGL requirements remain incomplete. The owner
  changed the active creative direction to 2D imagery. Existing 3D studies
  are retained with their original limitations and evidence.
- No founder sign-off or franchise rights clearance has been recorded.

## Private candidate review

The atlas and director desk offer an explicit Held studies toggle. It defaults
off and shows source-held candidates with a visible warning after opt-in.
Flag-review and hash checks remain in force. Held candidates have no authored
focal marker and cannot be promoted by this control. Screen boards continue to
exclude held images.

### Direction queue and review

The private visual brief index includes 1,347 events without indexed artwork and
339 events with authored candidates on hold in the current queue. A held
candidate remains in the queue to preserve its authored direction.
Its direction proposals are drafts and need source, composition, flag and
rights review before any image generation or release. Manual-review entries
have no proposed staging. Counts are in
`CINEMATIC_VISUAL_BRIEFS.json` under `counts`.

Sampled semantic QA found unsupported staging and location conflicts.
The affected proposals were held in `cinematic/visual_brief_qa_holds.json`.
The index enforces those holds. Source hash checks establish linkage only.
The remaining proposals have no independent founder approval.

The artwork release gate currently authorizes no production release.
The scene effects are silent by default. The director's desk offers an
explicit opt-in sound control. Audio and framing remain review proposals.

### Private motion studies

Fifteen held stills have six-second 2D motion previews with proposed score.
The clips are linked from the motion study viewer and remain unapproved.
The validation checks verify file hashes and stream metadata. Browser playback
checks verify the controls and dimensions. Source fidelity and listening
approval remain outstanding.

### Story-by-story review

The private story review view preserves all 205 paths and 2,139 source
records, with observations separated from ordered recaps. It provides
source-beat reveals, opt-in hash-verified held media, proposed score auditions
and 2D framing previews. Fifteen scenes have rendered motion clips.
The other indexed images remain held and 1,347 events have no indexed art.
The view does not fill those visual gaps or establish founder approval.
Desktop and mobile browser evidence is in `cinematic-qa/story-cut-evidence.json`.

### Alternate screen studies

A separate private set of 36 screen boards includes held scene studies where
appropriate. The original screens remain available. The alternate boards have
72 desktop and mobile Chrome captures and preserve all 107 declared edge IDs.
The screen viewer demonstrates proposed navigation. It does not implement
production permissions. Source fidelity, interaction review and founder
approval remain outstanding.

### Shot-study review and evidence

The private story viewer now includes 45 alternate 2D framing crops linked to
15 events and their existing slot IDs. These crops reuse the same still for
each event. They do not show independent action. The independent findings in
`SHOT_STUDY_REVIEW.md` identify ambiguous focal details. All remain held.
Six actual desktop and mobile browser captures are recorded under
`shot-study-qa/`. Run `cinematic/validate_shot_evidence.py` with the project
virtual environment to verify their hashes and dimensions.

Additional contact-sheet reviews are recorded in `NEXT_ART_REVIEW.md` and
`ART_REVIEW_BATCH_*.md`. Some review batches overlap. These observations
require full-resolution confirmation and do not change release status.

## Policy reconciliation

The current `cinematic/blocked-scenes.json` lists 35 IDs, including four with indexed held art (`w11-s3`, `w39.4-1`, `w42.5-3`, `w47-1`). Keep these excluded from promotion. Thirty-one policy IDs have no indexed art. Recent blocked requests `w80.8-s1`, `w82.5-s1` and `w82.8-5` must not be retried.

## Recent visual findings

Keep `w49.5-s1` held for a logo review. The foreground car has an oval hood badge and background vehicles have small badges. `w49.3-1` leaves the handbook action implicit and `w49.5-6` shows a corridor without a clear jump. These observations do not grant approval.

Additional checkpoint-only studies remain excluded or ambiguous, including w70-s2, w71-s1, w72-s2 and w83-s4. They add no indexed coverage or approval. The consolidated hash audit passed. Full crop integrity and linkage validation passed for 2,376 frames. Independent shot approval remains pending.

Latest blocked output w6-s8 remains unbuilt. Excluded studies w5-8, w5-9 and w6-5 remain outside coverage. See `cinematic/generated_study_exclusions.json`.

The combined batch excluded w10-1, w10-9, w10-s6, w17-8, w18-s3, w20-6, w20-s2, w21-s7 and w16-s3. The last has a blank dial that does not establish the source delay.
