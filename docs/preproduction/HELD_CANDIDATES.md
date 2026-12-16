# Held visual candidates

The two folders under `held-candidates/` contain private, unapproved 2D
studies. They do not count as additional indexed artwork or approved shots.
The December 16 spatial batch contains alternatives for already indexed
events. The navigation batch contains unindexed candidates. The moderated
w26-s5 request produced no image and was not retried.

Verify the packaged bytes and source links from the production root.

    ../.venv/bin/python cinematic/prepare_held_candidates.py --verify-package docs/preproduction/held-candidates/december-16
    ../.venv/bin/python cinematic/prepare_held_candidates.py --verify-package docs/preproduction/held-candidates/navigation-december-16

The next task is to compare each candidate at full size with its source beat,
check identity, chronology, flags and other unwanted marks, and record an
explicit review. For alternatives, compare the existing image before
selecting a replacement. Keep rejected candidates out of the intake.

After review, stage only accepted candidates with the existing
`cinematic/ingest_generated_studies.py` contract. Its intake requires an
explicit flag review and a verified staging directory. Rebuild the indexes,
panels, screen studies and evidence, then rerun the source, panel, navigation
and media validators. All accepted candidates remain on source-fidelity and
rights hold until separately approved.
