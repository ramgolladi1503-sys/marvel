# Director playback recheck

## Current evidence

The browser suite was run in Chrome with the project Playwright environment on
2026-12-16. `test_story_cut_browser.py` passed across 205 paths, source order,
held reveals and mobile width. `test_screen_studies_browser.py` passed for 36
screen states and 107 navigation edges. The director motion test passed for
held muted motion, stop restoring the still, reduced motion, and the bounded
Stark opening crop proposal. The dissolve test passed timed transitions, stop
cleanup and reduced-motion cuts. Failure-path checks passed silent fallback
and late optional data behavior. Audio controls passed default-off, reveal,
effect request and failure recovery checks.

The Stark camera proposal is limited to w1-1 through w1-3. It animates a
small crop of the existing still. Reduced-motion preference skips that
animation. It does not imply parallax, depth or spatial navigation. All three
images remain held for source-fidelity review.

## Remaining limits

- Browser automation does not establish behavior on physical devices or every
  audio output device.
- The 205 score reels pass file-level checks, but listening and founder
  creative approval are still outstanding.
- The 2D crop proposal only covers the first three Stark recap images. Other
  scenes use the generic full-frame framing treatment or written proposals.
- Every artwork candidate remains held. Rights clearance and founder approval
  are separate gates.

No music or artwork approval is claimed by this recheck.
