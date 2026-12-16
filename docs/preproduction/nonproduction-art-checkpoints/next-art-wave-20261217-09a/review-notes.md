# Wave 09a — source-guided image proposals

**Status: HELD_FOR_INDEPENDENT_REVIEW.** These are private checkpoint images, not production assets. No production index, repository file, camera, audio, or WebGL scene was changed.

## Files created

- `w10-s6.png` — visual proposal for `w10-s6`, “Quill challenges Ronan to dance.”
- `w16-s4.png` — visual proposal for `w16-s4`, “Peter catches the elevator.”
- `manifest.json` — complete prompt text, source mapping, IDs, camera and interaction draft links, image hashes, dimensions, corner samples, inspection notes, limitations, and hold status.
- `review-notes.md` — this scope and review record.

## Selection and source evidence

I scanned all existing checkpoint `manifest.json` files before selection. The two selected IDs are not present in their record or exclusion lists. The earlier candidate `w20-s3` was not included: its exploratory generation added an extra participant unsupported by the source event, and the current cinematic index already contains held art for that ID. That exploratory output remains in the local Codex image cache and is not part of this wave.

- `w10-s6` is a companion observation under path 10. R7 says “Quill challenges Ronan to dance,” gives Xandar as the location cue, marks the asset association `CUE_MATCH_CANDIDATE`, and says event-specific acting and staging still need review. R15 says the Xandar study is provisional, not an exact set. The image therefore uses two anonymous adult silhouettes and posture only; it does not assert city architecture or choreography beyond the challenge gesture.
- `w16-s4` is a companion observation under path 16. R7 says “Peter catches the elevator,” gives the Monument cue, marks the scene `BLOCKING_ONLY`, and leaves geometry and staging for review. R15 says the set-temple study is provisional, not exact. The image therefore uses one anonymous figure with a compact, unbranded elevator-car study and no Monument architecture.

The source details, camera draft, visitor-action and next/previous relationships are copied into `manifest.json` from the current R7, R15, and R6 records. The source camera sequence is a draft only; this image task did not execute it. The existing R5 model-study previews are listed as review references, not generation inputs and not verified film frames.

## Visual inspection and file validation

Both selected files are PNGs at 1672 × 941. Their SHA-256 hashes and byte sizes are in `manifest.json` and were computed from the copied checkpoint files. Full-size visual review observed no flags, national or religious symbols, readable text, logos, watermarks, or extra unsourced figures. Both show a broad horizontal open-top platform, visible rocky sidewall, cyan light at left, and gold light at right. No upright ring, dome, tunnel, or cloche is present.

Sampled corner colors are near-black but are not exactly RGB `#050811`; the prompts requested that background, but image generation did not produce exact corner values. The actual values are recorded in the manifest. This is a review limitation, not a pass claim.

## Remaining review and limits

- Generated silhouettes, clothing colors, and proportions may imply recognizable character likeness or costume palettes. They are not confirmed actor likenesses or exact costumes; rights review is not complete.
- These are source-guided still proposals, not verified film frames or approved event states.
- Camera movement, scene transitions, audio, and visitor interactions have source-linked specifications only. No audio asset, actual camera animation, WebGL draw-call/framebuffer evidence, playable scene, or interaction implementation was produced here.
- Founder approval and independent source-fidelity review remain outstanding. Keep both images held unless that review explicitly accepts them.

## Validation performed

- Checked all four sampled corner pixels per final PNG, dimensions, image mode, byte size, and SHA-256 from the final copied files.
- Visually inspected both full-size images for composition, forbidden symbols/text/logos, extra figures, and platform/rim treatment.
- No code tests were run or added; this checkpoint contains raster proposals and metadata only.
