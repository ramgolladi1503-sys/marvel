# Unified private production review

Open `cinematic/production-review.html` through the local review server. The
review joins source events, proposed timing, interactions, held artwork,
framing crops, score studies and scoped spatial evidence. Title permission
precedes loading event details or media. Screen links open the permission-aware
navigation preview. Desktop and mobile capture links require permission for
all associated source titles.

## Frozen checkpoint, 17 December 2026

The index covers 36 screens, 107 navigation transitions, 205 paths and 2,139
source events. It contains 832 events with held artwork and 871 held image
files. Another 1,307 events lack indexed artwork, including 31 policy-blocked
or excluded events. There are 2,496 proposed framing slots out of 6,417, leaving
3,921 slots unbuilt.
Framing crops reuse stills and do not establish independent shots. Zero panels
and zero events have approval.

There are 29 original editorial score mixes with 87 stems, 38 editorial
direction proposals and 10 scoped spatial studies. The score studies require
listening and rights review. Direction proposals and 2D camera moves remain
provisional. Spatial browser evidence applies only to the named studies and
their stated limitations. Screen captures and navigation choreography are
review material. See `HELD_CANDIDATES.md` for candidate history and exclusions.
Twenty additional stills passed separate visual screening and were indexed
with source-fidelity hold status. Conflicting or weak scene matches remain excluded.
Wave G's `w40.2-1` proposal was excluded: its landing pad and aircraft were not
supported by the source beat, and the figures were not clearly identifiable.
The candidate and independent review remain outside the production index.

The newly imported holds reuse one still across establish, approach and hold
panels; they are not independent shots. Camera sequences are draft-only, without
semantic locators or collision certification. Their event-level audio fields
have no audio assets. `w4-9` has no certified before/after state IDs, and
`w6-12` offers a city-map action with no declared destination/control. The
`w8-s6` location must not be represented as verified Greenwich geometry.
See `cinematic-qa/scene-direction-audit-20261217.md` for the hash-bound
12-event direction review and the complete unresolved findings.

## Run locally

From the production root, use the project Python environment:

```sh
../.venv/bin/python cinematic/build_production_index.py --check
../.venv/bin/python cinematic/validate_production_index.py --verify-media
../.venv/bin/python cinematic/test_production_review.py
python3 -m http.server 8765 --bind 127.0.0.1
```

Open http://127.0.0.1:8765/cinematic/production-review.html . Use
`?event=w1-s2` to select a source event after title permission. The media
validator reads linked files and may take time on the volume. The browser
checks media hashes before use. Stop on validation failures.

## Review and rollout

Rebuild with `../.venv/bin/python cinematic/build_production_index.py` after
approved changes to the source indexes, spatial manifest or policy files.
Review the diff and repeat the checks. The score checkbox controls optional
audio. Existing local review pages remain available. No database migration is
required.

Review title gates, screen captures, timed cuts, sound and each linked study.
Record source fidelity, rights and founder decisions separately. Full independent
shots, remaining imagery, scene-specific direction and technical and visual
acceptance remain open. Final website production has not been cleared.
