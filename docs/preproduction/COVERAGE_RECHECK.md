# Coverage recheck

Read-only reconciliation of the current local manifests. No artwork, panels or
screens have been approved by this audit.

| Measure | Verified manifest count |
| --- | ---: |
| Source events / indexed events | 2,139 / 2,139 |
| Story paths | 205 |
| Required panel slots / unique storyboard slots | 6,417 / 6,417 |
| Events with artwork candidates / without candidates | 453 / 1,686 |
| Source-fidelity-held events | 453 |
| Held image records | 486 |
| Indexed world image records | 3 |
| Archived superseded image records | 22 |
| Proposed framing slots / rendered panel references | 1,359 / 1,359 |
| Unbuilt panel slots | 5,058 |
| Independent shots / approved panels | 0 / 0 |
| Private motion study events | 15 |
| Private shot study events / crop frames | 15 / 45 |
| Shot studies needing focus review | 15 |

## Interpretation

The 486 held image records map to 453 events. Three indexed world images have
no event ID and do not establish event-level approval. The 1,359 rendered panel
references reuse source stills across three framing phases. The 45 shot-study
frames are alternate crops of 15 stills, with the same 15 events as the motion
manifest. They provide no evidence of independent shots or changed action.
All 15 shot studies and motion studies remain held for source-fidelity review.

## Checks

The read-only coverage audit with SHA-256 verification found no missing files,
unsafe paths, mismatched hashes, unknown source IDs or duplicate image paths
in the art manifest. The shot-study validation passed. An independent hash
check of all 45 frame files and their source stills, slot bindings and 15
motion clips found no discrepancies. The six browser evidence screenshot hashes
also matched their evidence manifest. These screenshots cover one event at
two viewports and three phases, with no founder approval. These checks establish file integrity
and associations, with visual fidelity and founder approval still outstanding.

The existing coverage report's proposed framing count agrees with the
storyboard. Any description of the 45 frames as independent shots, or of
the 1,359 rendered panel references as approved panels, would overstate
coverage. The art and storyboard counts do not establish source identity,
location accuracy, rights, flag clearance or final approval.

## Reproduce

From the production directory with its virtual environment active, run
`python cinematic/coverage_audit.py --verify-hash` and
`python cinematic/render_shot_studies.py`. The second command validates
the existing manifest and frames without writing them.
