# Wave 10b-a — source-guided image proposals

**Disposition: HELD_FOR_INDEPENDENT_REVIEW.** This folder is a nonproduction checkpoint. No cinematic index, art map, code, or production asset was changed; nothing was staged or committed.

## Files created

- `w10-s4.png` — proposal for `w10-s4`, “Gamora confronts Nebula.”
- `w18-s1.png` — proposal for `w18-s1`, “Erik identifies a stolen object.”
- `manifest.json` — full generation prompts; source IDs, R7/R15/R6 citations and records; camera and visitor-action draft references; image hashes, dimensions and corner samples; limitations and held disposition.
- `review-notes.md` — this scope and review record.

## Candidate audit

Before generation, the event IDs were cross-checked against `CINEMATIC_ART_MAP.json`, all nine manifests under `docs/preproduction/nonproduction-art-checkpoints/`, and every key in `cinematic/blocked-scenes.json`. Both selected IDs were absent from those sources and had empty `art` arrays in `CINEMATIC_INDEX.json` at the recorded source commit. The exact source hashes and audit counts are in the manifest.

## Source grounding

- **w10-s4:** R7 records “Gamora confronts Nebula,” location cue Knowhere, model status `CUE_MATCH_CANDIDATE`, and scene-specific acting/staging work still required. R15 says the Knowhere study is provisional and not an exact set. The image shows two generic adult figures facing one another on a neutral rocky disk; it does not assert Knowhere architecture or choreography.
- **w18-s1:** R7 records “Erik identifies a stolen object,” Museum cue, `BLOCKING_ONLY`, and exact location, era, continuity, actors, props and state work still required. R15 describes a provisional gallery study and directs attention to the discovered object. The image uses one anonymous figure and an unmarked placeholder object on a simple plinth; it does not identify the object or claim an exact gallery.

Source-linked R6/R15 camera blocking, visitor action, and transition are copied into the manifest. They remain draft specifications; this task did not execute camera motion or implement the interaction. Existing R5 model-study previews are listed as review references only and were not used as image-generation inputs.

## Visual and file review

Both final PNGs are 1672 × 941. SHA-256, file size, color mode, and four sampled corner pixels are recorded in the manifest and were checked from the copied files. Full-size review observed no flags, national or religious symbols, readable text, logos, watermarks, weapons, or extra figures. Both images show the requested horizontal open-top disk, thick rocky sidewall, cyan-left/gold-right rim, elevated view, and no upright enclosure.

The sampled corners are near-black, but not exact RGB `#050811`; exact values are recorded in the manifest. This is a remaining visual gate. The prompts requested a flat `#050811` field, but the generated PNGs do not prove exact color compliance.

Several exploratory generations were excluded before packaging because one w10-s4 draft used distinctive colored skin/head shapes, another faced away from the confrontation, and one w18-s1 draft cropped the figure against the platform. These are not included in this batch.

## Limitations and next review

- These are source-guided illustrative stills, not verified film frames, exact sets, approved event states, or approved artwork.
- Character silhouettes and clothing may still imply likeness or costume; rights clearance and independent visual review remain open.
- The w18-s1 artifact is unspecified in source. Its unmarked metal form is a placeholder only.
- No actual WebGL scene, draw-call/framebuffer evidence, executed camera movement, playable interaction, or audio asset was created.
- Founder approval remains outstanding. Keep both images held until independent source-fidelity and visual review is complete.

## Validation performed

- Verified each final PNG's dimensions, format, byte size, SHA-256 and corner RGB samples.
- Manually inspected both full-size images for scene readability, platform composition, forbidden symbols/text/logos, and extra figures.
- No code tests were run or added; this checkpoint contains raster art and metadata only.
