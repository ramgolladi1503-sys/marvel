# Current cinematic continuation

The active direction is the user's 2D circular-diorama treatment. Existing 3D
files remain preserved as historical work. No new 3D production is underway.

## Verified status

The latest coverage build contains 2,139 source events, 205 story paths, 36
screen states, and 107 mapped navigation edges. Artwork is indexed for 617
events through 656 image files, all held for source review. Another 1,522
events have no indexed art, including 11 blocked events. There are 1,851
framing crops against 6,417 panel slots, 4,566 unbuilt slots, zero independent
shots approved, and zero approved panels. The provenance intake contains 170
image studies.

The source-ID audit and blocked-art reference scan passed. Browser tests passed
for the 36 screen studies, 107 edges, 205 paths, mobile layout, held-media
reveals, reduced motion, timed dissolve, and silent audio fallback. These
checks establish data integrity and preview behavior. They do not establish
source fidelity, rights clearance, founder approval, or production readiness.

The four-hour submission target was missed. Image generation was unavailable
until 2026-12-16 05:10 UTC, then resumed. No purchase or public release was
made. Scenes rejected by the safety system were not retried. Generated images
are below native 8K resolution and remain private review art.

## Next executable work

1. Preserve the current private branch and push a tested checkpoint to the
   private repository. Keep unrelated dirty 3D files and existing QA captures
   untouched.
2. Continue source-specific stills only where the source and visual treatment
   can be represented faithfully. Preserve event IDs, source page, prompt,
   hash, flag review, and limitations. Keep all candidates held.
3. Rebuild and verify after each batch with `cinematic/seal_reviews.py`,
   `cinematic/build_index.py`, `cinematic/build_live_map.py`,
   `cinematic/build_art_queue.py`, `cinematic/build_panels.py`,
   `cinematic/build_director.py`, and `cinematic/build_storyboard.py`.
4. Present the complete private storyboard for founder and rights review. Do
   not begin final website production until the founder approves it.

## Local review

From the production directory, run `python3 -m http.server 8767 --bind
127.0.0.1`. Review `cinematic/director.html`, `cinematic/story-cut.html`, and
`cinematic/sound.html`. Held images require the explicit review control. Audio
is opt-in. The 2D scale and dissolve previews do not claim spatial exploration.

## Historical 3D work

The former 3D/WebGL requirements remain incomplete and are out of the active
visual direction after the user's 2D pivot. Their files and limitations remain
in the production folder for reference. They are not grounds to claim WebGL
coverage or production readiness.
