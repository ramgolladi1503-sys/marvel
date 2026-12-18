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
| `w61-s3` | Peter humiliates MJ | `cinematic-art/reviewed-w61-s3-20261218/diorama/w61-s3-e2cd401286.png` | New held concept; generic club and nonverbal embarrassment. Possible screen-character likeness, exact club, and staging remain unresolved. |
| `w4-5` | Loki learns his parentage | `cinematic-art/reviewed-w4-5-20261218/diorama/w4-5-443c0d5906.png` | New held symbolic identity study. It avoids asserting a physical set; likeness, exact final-film staging, rights, and founder approval remain unresolved. The [screenplay source](https://thescriptsavant.com/movies/Thor.pdf#page=61) places the reveal exchange in a Vault sequence, while R15 says Jotunheim is contextual and requests a neutral identity study. |

Every active asset above was visually inspected for visible flags or national symbols; none were observed. This is not a rights clearance or a canonical-fidelity approval.

## Excluded or rejected generation attempts

| Event | Candidate | Decision |
| --- | --- | --- |
| `w39.5-5` | `held-candidates/parallel-20261218-visual-wave/w39.5-5.png` | Excluded from active scene art because R15 requires a neutral slate only. The generated confrontation remains archived for audit. |
| `w39.6-6` | `held-candidates/parallel-20261218/w39.6-6/w39.6-6.png` and `w39.6-6-retry/w39.6-6.png` | Rejected for event mismatch: the saved pixels showed a domestic interior rather than the proposed expanding neighborhood boundary. Preserved in the candidate archive. |
| `w39.7-7` | `held-candidates/parallel-20261218/w39.7-7/w39.7-7.png` | Rejected as byte-identical to the prior `w33-s3` candidate; never mapped to this event. |
| `w39.7-7` | `held-candidates/parallel-20261218-visual-wave/w39.7-7.png` | Excluded from active scene art because R15 requires a neutral slate only. The two-woman reveal image remains archived. |
| `w4-5` | `cinematic-art/generated-20261215/diorama/w4-5.png` | Excluded from active coverage: it stages the parentage reveal in a literal Jotunheim hall, contrary to R15’s contextual-anchor caveat. The original image and provenance are preserved. SHA-256: `3a8d6c1e3e82ad149783b36045463d10628adf40b45d43654fd16517a21bd748`. |
| `w1-s5` | `cinematic-art/generated-20261218-stark-refill-c/diorama/w1-s5-diorama.png` | Earlier render excluded from active mapping because its car grille has a visible badge; the cleaned v2 remains the active held candidate. Original file preserved. SHA-256: `9c1ccb0d69f8f89c551bcccf10f091346902371736ddeb20eff8c3064105cf68`. |
| `w6-s8` | `cinematic-qa/excluded-generation-attempts/w6-s8-neutral-only.png` | Excluded because R15 requires a neutral slate only; the generated rooftop, portal and skyline staging is not source-authorized. Hash: `f9dd431daa59e31f6d28d7278f7591c6cc392bebc9b70941b91aacfe8ffb2ad8`. |
| `w11-s7` | Private generated-image quarantine; SHA-256 `6f8479c112731456249f5558e54fd601da6c45a4999e196da21c77fae4a9d6be` | Excluded because an existing hard block requires outputs to remain in private quarantine only. No active package or index entry was created. |
| `w10-8` | No output asset | The image service rejected the request; no image was retained and the scene remains unbuilt. No retry was made. |

The importer now rejects new event-scene artwork when the R15 `visible_set_policy` requires a neutral production slate. Camera-crop proposals are removed for those slate-only events, including historical candidate links; their displayed slate remains static.

During the resumed 2026-12-18 batch, `w61-s3` was imported as one new held image and remains unapproved. The `w11-s7` render stayed private due to its hard block. Two additional generation requests were rejected by the image service and were not retried; they created no reviewable image assets. Excluded generations do not count toward image coverage or throughput.

## Coverage snapshot

The refreshed package covers 205 paths, 2,139 source events, 6,417 panel slots, 36 screen states, and 107 declared transitions. The committed index grew from 1,172 candidate event IDs at `31dd77e` to 1,174 at `872f625`; `w25-s2` and `w61-s3` add two held candidates since then. Current coverage is 1,176 candidate event IDs, 502 effective scene-image events, 674 audit-only candidate links under slate-only R15 policy, 1,590 neutral slates, and 47 events without either permitted scene art or slate (36 manual editorial/source clarification, 8 blocked, 3 safety no-retry). Hash verification reports 3,528 raw proposed panel associations; 1,506 are linked to effective scene-image candidates. No image or panel is approved.

Earlier 1,182/1,183 figures are stale: neither matches the committed checkpoint index nor the current hash-verified index. `CINEMATIC_COVERAGE.json` and `PREPRODUCTION_VALIDATION.json` are the current machine-readable reports. These counts do not establish rights, canonical likeness, camera executability, or founder acceptance.

See `PREPRODUCTION_VALIDATION.json`, `CINEMATIC_COVERAGE.json`, and the per-batch `cinematic-qa/held-candidate-audit-*.json` records for machine-readable evidence.
