# Unified private production review

Open `cinematic/production-review.html` through the local review server. The
review joins source events, proposed timing, interactions, held artwork,
framing crops, score files and scoped spatial evidence. Each title requires
explicit permission before event details or media are loaded. Screen links
open the permission-aware navigation preview. Desktop and mobile capture
links require permission for all associated source titles.

The 6,417 indexed slots include unbuilt and held slots. Crops reuse source
stills and do not establish independent shots. Framing playback uses timed
2D cuts, with pause and stop controls. Sound is loaded separately by choice. Editorial addenda contain proposed
camera, interaction and sound cues keyed to exact source beats. They do not
approve imagery or replace the governing source. A spatial link can refer to
an adjacent cut. Browser evidence covers only the named study. Screen
transitions remain proposed choreography. No founder or rights approval is
implied.

## Run

From the production root

    python3 cinematic/build_production_index.py
    python3 cinematic/build_production_index.py --check
    python3 cinematic/validate_production_index.py --verify-media
    ../.venv/bin/python cinematic/test_production_review.py
    python3 -m http.server 8767 --bind 127.0.0.1

Open `http://127.0.0.1:8767/cinematic/production-review.html`.
Use `?event=w1-s2` to select a source event after title permission.
The browser verifies path, image and score hashes before loading media.
The full media check reads all linked files and may take time on the volume.

## Configuration and migration

The builder uses the existing source indexes and policy files listed in
`cinematic/build_production_index.py`. The validation flag `--verify-media`
adds byte checks. No production application behavior changes. Rebuild after
source, spatial manifest or policy changes and rerun the browser test.
Keep unapproved and blocked material out of production.

## Review rollout

1. Rebuild after the source and spatial manifests are frozen.
2. Run the byte verification and local Chrome test above. Stop if either fails.
3. Review the title gates, screen captures and timed cuts locally.
4. Record source fidelity, rights and founder decisions separately before any
   production handoff.

The new controls are the opt-in score checkbox and the builder's `--check`
and validator's `--verify-media` flags. No runtime service configuration or
database migration is required. Existing review pages remain available.

## Checkpoint status

The review indexes 36 screens, 107 transitions, 205 paths and 2,139 events.
Of 792 events with indexed held artwork, 788 are displayable in this review
and four remain policy-withheld. The source has 2,376 proposed crops,
2,364 of which are displayable here. The other 4,041 slots are unbuilt.
No independent shot slots or events are approved. Nine scoped spatial studies
provide limited WebGL evidence. There are 87 source-authored directions,
14 additional editorial proposals and 2,038 rule-based drafts.

Nineteen further candidates are preserved separately under
`held-candidates/`. Ten are alternatives to existing artwork and nine are
unindexed candidates. They have no approval and do not increase coverage.
See `HELD_CANDIDATES.md` for verification and the next review task.

The original submission window has elapsed. Source fidelity, independent
shots, remaining imagery, full scene-specific direction, listening and rights
review, and founder approval remain open. Final website production is not
cleared.
