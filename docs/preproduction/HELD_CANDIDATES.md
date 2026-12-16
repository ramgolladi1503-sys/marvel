# Held visual candidates

The private packages under `held-candidates/` preserve unapproved 2D studies
and their source records, prompts, hashes and review notes. Packages include
historical alternatives and candidates since indexed. Do not add package
counts to indexed coverage. Indexed artwork remains on source-fidelity hold.

The packages are `december-16`, `navigation-december-16`,
`navigation-december-17`, `navigation-december-17b`,
`navigation-december-17c`, `navigation-december-17d`,
`alternate-december-17`, `alternate-december-17b` and `alternate-december-17c`. The December 17 review checkpoints are stored in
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

The packaged wave candidates are `navigation-december-17d` and
`alternate-december-17c`. Their `visual-review.json` files retain five
ELIGIBLE_HOLD decisions and exclude w40.5-5. They do not add indexed coverage
until explicitly imported. Verify both packages and dry-run the import from
the production root after reviewing the findings

```sh
set -e
P=../.venv/bin/python
for package in navigation-december-17d alternate-december-17c; do
  dir="docs/preproduction/held-candidates/$package"
  "$P" cinematic/prepare_held_candidates.py --verify-package "$dir"
  "$P" cinematic/import_reviewed_candidates.py --package "$dir" --review "$dir/visual-review.json" --batch-id "$package"
done
```

Dry runs do not import artwork. The importer creates a local lock directory
when needed. To import these reviewed candidates as holds, append
`--write` to each importer command and rebuild as described in `NEXT.md`.
These imports remain source-fidelity holds.
