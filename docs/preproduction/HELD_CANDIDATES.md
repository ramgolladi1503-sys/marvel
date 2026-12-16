# Held visual candidates

The private packages under `held-candidates/` preserve unapproved 2D studies
and their source records, prompts, hashes and review notes. Packages include
historical alternatives and candidates since indexed. Do not add package
counts to indexed coverage. Indexed artwork remains on source-fidelity hold.

The packages are `december-16`, `navigation-december-16`,
`navigation-december-17`, `navigation-december-17b`,
`navigation-december-17c`, `navigation-december-17d`,
`navigation-december-17e`, `navigation-december-17f`,
`alternate-december-17`, `alternate-december-17b`, `alternate-december-17c`,
`alternate-december-17d`, `wave-h-diner`, `wave-i-shield`, `wave-j-crater`,
`wave-k-hammer`, `wave-m-capture`, `wave-n-portal`, `wave-p-bifrost`,
`wave-q-overpass`, `wave-s-prison-cell`, `wave-t-cube`, `wave-u-transform`
and `wave-v-neutral-hammer`. The December 17 review checkpoints are stored in
the sibling `../checkpoints/` directory relative to the production root.
Independent flag reviews cover visible imagery only. They do not establish
identity, source fidelity, rights or founder approval.

## Verify packages

From the production root, run

```sh
set -e
for package in docs/preproduction/held-candidates/*; do
  ../.venv/bin/python cinematic/prepare_held_candidates.py --verify-package "$package"
done
```

This checks source links, image dimensions, hashes and policy exclusions.
Inspect each image against its source beat before any intake. Compare
alternatives with existing artwork. Exclude mismatched settings, identities
and unwanted marks. The nav-next checkpoint excludes w79.8-s1 and w72-s2 for
setting mismatch. It retains w79.7-s1 and w49.5-s1 as unapproved studies.
Moderation-blocked requests remain excluded and must not be retried.

Use `cinematic/import_reviewed_candidates.py` for explicitly reviewed candidates.
Rebuild the source indexes and review outputs and run the source, panel,
navigation and media validators. Keep rejected material out of intake. All
indexed candidates remain subject to separate source-fidelity and rights review.

The sibling checkpoints also retain `next-wave-a-20261217` and
`next-wave-b-20261217`. These are outside indexed coverage. Wave A has an
independent review in `next-wave-a-review-20261217.json`. Wave B has an independent review in
`next-wave-b-review-20261217.json`. Neither checkpoint grants approval.

Eight candidates from A/B, C and E are now indexed as source-fidelity holds.
The remainder stay outside indexed coverage pending review or remain excluded.
In particular, w70-s2 received conflicting findings in wave E and weak-cue
exclusions in C and D. It is excluded from the E import package until a new,
specific visual resolves that discrepancy. Wave C excluded w70-s2 and w18-5,
while retaining w39.9-s1 as a hold. Wave D excluded both candidates. Wave E
excluded w70-s2 and the accepted w57-s5 and what1.2-s1 into a separate package.
Review the immutable checkpoint reports before any additional intake.

Wave G proposed `w40.2-1` with the requested diorama treatment, but its
independent review excluded the scene: the landing pad and aircraft are not
supported by the source beat, and the figures are not clearly identifiable as
the named characters. No flag, logo, badge or readable text was observed. Keep
the image and review in the sibling checkpoint only; do not import it.

```sh
set -e
P=../.venv/bin/python
for package in navigation-december-17d alternate-december-17c \
               navigation-december-17f \
               alternate-december-17d; do
  dir="docs/preproduction/held-candidates/$package"
  "$P" cinematic/prepare_held_candidates.py --verify-package "$dir"
done
```

This verifies packages only. Existing images are already indexed as
source-fidelity holds. Do not rerun intake for them. Excluded and disputed
variants require new source-specific evidence and a fresh independent review
before they can be considered for intake.

Twelve additional candidates passed separate visual screening and were
imported as source-fidelity holds: `w4-s3`, `w5-s6`, `w4-s5`, `w4-8`,
`w6-3`, `w6-12`, `w4-9`, `w9-s5`, `w10-s3`, `w6-1`, `w6-5` and `w8-s6`.
This makes 20 new hold-only candidates in total across the earlier eight and
these twelve. Wave F's `what3.8-3`, wave G's `w40.2-1`, wave L's `w5-5` and
wave W's `w9-s2` remain excluded; W was excluded for a strong actor-likeness
concern. Waves O (`w6-s6`) and R (`w10-9`) were moderation-blocked and were not
retried. These exclusions are not in the indexed artwork. Flag/logo/text
screening does not establish source fidelity, rights or identity clearance.

Direction review also found each imported still reused across establish,
approach and hold panels; these are linked framing crops, not independent
shots. Camera movement remains draft-only (`BOUNDS_BLOCKING_DRAFT`, no semantic
locator, collision certification false), and the imported beats have no
event-level audio asset. `w4-9` lacks certified before/after state IDs and
`w6-12` has a city-map interaction without a declared destination/control.
`w8-s6` must not be described as verified Greenwich geometry. Resolve these
issues before founder review or production.
