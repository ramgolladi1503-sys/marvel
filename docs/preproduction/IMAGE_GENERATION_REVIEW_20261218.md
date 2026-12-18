# Image generation review — 2026-12-18

Private production review only. Generated images are proposal assets and remain unapproved. The founder has not approved these candidates. The R15 source contract, title permissions, and source-fidelity gates remain authoritative.

## Active held candidates

| Event | Source beat | Active package result | Current disposition |
| --- | --- | --- | --- |
| `w19-s6` | Shuri tries to separate Vision from the Stone | `cinematic-art/reviewed-parallel-visual-wave-v2-20261218/diorama/w19-s6-81e011c3c9.png` | Held concept; lab, identities, artifact design, and staging are unverified. |
| `w19-12` | Thanos snaps | `cinematic-art/reviewed-parallel-visual-wave-v2-20261218/diorama/w19-12-996e2baede.png` | Held symbolic concept; identity, gauntlet, chronology, and precise staging are unverified. |
| `w39.6-6` | Wanda expands the Hex | `cinematic-art/reviewed-parallel-visual-wave-20261218/diorama/w39.6-6-4e9a100cc0.png` | Held alternative; an earlier art candidate already exists. Exact boundary staging remains unverified. |
| `w40.1-s1` | Sam discusses the shield with Rhodey | `cinematic-art/reviewed-parallel-w40-1-s1-20261218/diorama/w40.1-s1-5ff8f43016.png` | Held alternative; prior art retained. Likeness, shield design, gallery, and staging remain unverified. |
| `w25-s2` | A passenger records the fight | `cinematic-art/reviewed-w25-s2-20261218/diorama/w25-s2-1fb6937a84.png` | New held concept; generic bus and non-graphic distant disturbance. Exact bus, era, identities, and choreography remain unresolved. |

Every active asset above was visually inspected for visible flags or national symbols; none were observed. This is not a rights clearance or a canonical-fidelity approval.

## Excluded or rejected generation attempts

| Event | Candidate | Decision |
| --- | --- | --- |
| `w39.5-5` | `held-candidates/parallel-20261218-visual-wave/w39.5-5.png` | Excluded from active scene art because R15 requires a neutral slate only. The generated confrontation remains archived for audit. |
| `w39.6-6` | `held-candidates/parallel-20261218/w39.6-6/w39.6-6.png` and `w39.6-6-retry/w39.6-6.png` | Rejected for event mismatch: the saved pixels showed a domestic interior rather than the proposed expanding neighborhood boundary. Preserved in the candidate archive. |
| `w39.7-7` | `held-candidates/parallel-20261218/w39.7-7/w39.7-7.png` | Rejected as byte-identical to the prior `w33-s3` candidate; never mapped to this event. |
| `w39.7-7` | `held-candidates/parallel-20261218-visual-wave/w39.7-7.png` | Excluded from active scene art because R15 requires a neutral slate only. The two-woman reveal image remains archived. |

The importer now rejects new event-scene artwork when the R15 `visible_set_policy` requires a neutral production slate. Camera-crop proposals are removed for those slate-only events, including historical candidate links; their displayed slate remains static.

## Coverage snapshot

The refreshed package covers 205 paths, 2,139 source events, 6,417 panel slots, 36 screen states, and 107 declared transitions. The committed index grew from 1,172 candidate event IDs at `31dd77e` to 1,174 at `872f625`; `w25-s2` adds one held candidate after that checkpoint. Current coverage is 1,175 candidate event IDs, 501 effective scene-image events, 674 audit-only candidate links under slate-only R15 policy, 1,590 neutral slates, and 48 events without either permitted scene art or slate (37 manual editorial/source clarification, 8 blocked, 3 safety no-retry). Hash verification reports 3,525 raw proposed panel associations; 1,503 are linked to effective scene-image candidates. No image or panel is approved.

Earlier 1,182/1,183 figures are stale: neither matches the committed checkpoint index nor the current hash-verified index. `CINEMATIC_COVERAGE.json` and `PREPRODUCTION_VALIDATION.json` are the current machine-readable reports. These counts do not establish rights, canonical likeness, camera executability, or founder acceptance.

See `PREPRODUCTION_VALIDATION.json`, `CINEMATIC_COVERAGE.json`, and the per-batch `cinematic-qa/held-candidate-audit-*.json` records for machine-readable evidence.
