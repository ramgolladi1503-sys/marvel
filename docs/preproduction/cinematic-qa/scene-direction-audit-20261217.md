# Scene Direction Linkage Audit — 2026-12-17

## Scope and method

Audited the 12 newly held events `w4-s3`, `w5-s6`, `w4-s5`, `w4-8`, `w6-3`, `w6-12`, `w4-9`, `w9-s5`, `w10-s3`, `w6-1`, `w6-5`, and `w8-s6`. Compared the rebuilt cinematic index, director and storyboard with R15 scene contracts, R10 interactions/state pairs, source-atlas entries, and candidate visual reviews. This verifies internal record linkage and proposal consistency only. It does not establish film-frame fidelity, rights clearance, founder approval, or implemented behavior.

## Shared findings

- All 12 IDs resolve to their source event and have one linked artwork candidate, still held as `HOLD_SOURCE_FIDELITY_REVIEW`.
- Each has three storyboard slots (`establish`, `approach`, `hold`), but all slots repeat the same image hash and `independentShot=false`. These are not three distinct shots or a temporal action sequence.
- Eleven camera records are `BOUNDS_BLOCKING_DRAFT`; `w8-s6` is `NO_MODEL`. Semantic locators are null and collision certification is false. The proposed framing is image-crop based, not tested spatial camera motion.
- All 12 interaction records have `object_binding=REVIEW_REQUIRED`. Intended click copy is linked, but tested hotspots are not established.
- All event `sourceAudio` entries are silent and have no event audio asset. The director links optional score cues with playback default `OFF`; approved or actively playing sound is not established.

## Per-event audit

| ID | Source / visual linkage | Camera, interaction and reveal | Sound / mismatch |
|---|---|---|---|
| `w4-s3` | “Thor smashes a cup,” diner; the candidate shows the smashed-cup consequence, not an action sequence. | Generated Thor/Jane reaction framing; marker reveal and Next `w4-s4`. Same still across all phases. | `transition` cue linked, OFF; source silent. Camera is a proposal. |
| `w5-s6` | “Peggy tests the shield,” workshop; concept is aligned to the event. | Generated Peggy/Steve framing; marker reveal and Next `w5-s7`. Same still across phases. | `discovery` cue linked, OFF; source silent. Camera/hotspot unverified. |
| `w4-s5` | “Thor fails to lift the hammer,” crater; candidate is a failed-lift state. | Generated Thor-expression framing; marker reveal and Next `w4-s6`. Same still across phases. | `reflection` cue linked, OFF; source silent. Crop proposal only. |
| `w4-8` | “Mjolnir returns”; location unresolved, artifact-only contract. | Recap direction asks for Thor’s expression, unsupported by the isolated hammer scene. Hammer provenance/advance points to `w4-9`, but object binding is review-required. | `wonder` cue linked, OFF; source silent. Unsupported character framing. |
| `w6-3` | “Loki submits to capture,” Helicarrier; source beat linked to held candidate. | Recap frames Loki’s response; custody marker and Next `w6-4` linked, hotspot unverified. | `mystery` cue linked, OFF; source silent. Proposal only. |
| `w6-12` | “Natasha closes the portal”; visual review confirms only a mid-closure frame. A separate closed-state image is still needed. | City-map/companion/chapter choices are proposed with `next=null` and `related=[]`, so no destination is linked. Portal hotspot unverified. | `resolve` cue linked, OFF; source silent. Closure and route gaps. |
| `w4-9` | “Thor destroys the bridge”; candidate depicts a severed Bifrost crossing. | Toggle is offered, but R10 state pair is `before=asgard`, `after=null`, status `SEVERED_BRIDGE_ASSET_REQUIRED`. Next `w4-10` exists; valid state pair does not. | `tension` cue linked, OFF; source silent. Before/after interaction unsupported. |
| `w9-s5` | “Steve catches the returning shield”; linked to held candidate. | Generated Steve-response framing; marker and Next `w9-s6`. Same still across phases. | `resolve` cue linked, OFF; source silent. Camera/hotspot proposals. |
| `w10-s3` | “Groot pulls a component early”; linked to held candidate. | Generated Groot-response framing; marker and Next `w10-s4`. Same still across phases. | `tension` cue linked, OFF; source silent. Camera/hotspot proposals. |
| `w6-1` | “Loki steals the cube”; setting unresolved, artifact-only contract. | Recap asks for Loki’s departure, unsupported by the isolated cube scene. Cube reveal and Next `w6-2` referenced; binding unverified. | `mystery` cue linked, OFF; source silent. Unsupported character/action framing. |
| `w6-5` | “Banner transforms”; abstract comparison, not a sequence of transformation states. | Banner-response framing and annotation/cut to `w6-6`; all phases reuse one still, so no transformation progression is shown. | `wonder` cue linked, OFF; source silent. Transformation and camera movement incomplete. |
| `w8-s6` | “Mjolnir changes direction between realms,” Greenwich; candidate intentionally depicts only a neutral hammer/trajectory slate, no Greenwich or Thor. | Corrected direction frames the isolated hammer and explicitly excludes Thor/Greenwich claims; camera status remains `NO_MODEL`. Marker and Next `w8-s7` are linked. | `wonder` cue linked, OFF; source silent. A hammer slate cannot establish the canonical location or character staging. |

## Build evidence and disposition

At audit time, the rebuilt index check reported 205 paths, 2,139 events, 6,417 slots, 36 screens and 107 transitions; navigation review passed for 107 routes. Crop validation reported 2,496 frames, 832 events, 6,417 slots and zero independent shots approved. The production release gate reported 871 held candidates, zero ready for founder review and zero approved events. Full media-hash validation was still running when this note was drafted; its completion is not claimed here.

No event in this audit is production-approved. Distinct shots, executable/certified camera movement, tested object interactions, and approved sound remain incomplete. Resolve the bridge state pair, portal closed state and destination, and artifact/character or hammer/Thor framing mismatches before treating these beats as shoot-ready.

## Remediation update

The `w4-8` mismatch is corrected in `STARK_SCENE_DIRECTION_W1_W5.json`: focus is now the isolated Mjolnir artifact, and the direction explicitly excludes characters and setting. The director and storyboard were regenerated. All three panel slots now target the hammer, while retaining the same image and `independentShot=false`; the scene remains an unapproved source-fidelity hold. `cinematic/test_artifact_only_direction.py` checks the source contract, direction linkage and all three generated panel cues. A focused local Chrome review loaded the held scene, displayed the image and corrected cue, and reported no page errors. This does not resolve the other issues in this audit.

The `w6-12` camera focus is corrected from the unsupported "Natasha control room" to the portal's narrowing luminous seam. Its direction now identifies the image as an intermediate closure state. A scene-specific override stops on that state, warns that the final closed frame is absent, and keeps the city-map/companion routes unavailable because R10 supplies no destination IDs. The single image remains shared by all three panel slots, so the requested open-to-closed transition is still incomplete. The scene remains on hold. The focused regression test checks these limits against R15, R10, the regenerated director entry and all three panel cues.

The new `w5-1` candidate is linked to its source event and visually matches the requested circular diorama direction. Its training-ground set, wardrobe, faces, count and blocking remain interpretive because the source contract leaves location and camera unbuilt. The camera cue was revised to match the visible protective action and inert grenade. The image is held, not WebGL evidence, and not approved. A focused regression test checks the source NO_MODEL status and the held disposition.

## Independent Antigravity audit — 2026-12-17

The Antigravity conversation `fb947f94-3fbf-407f-aae1-b63084a3c730` was opened in the local Antigravity app under the Loreverse project. Its read-only audit checked the current checkout at `62363bf` plus the uncommitted candidate and direction files. This was an independent document/image review, not an automated scene validator and not a production approval.

The audit confirmed that the five w5-4 through w5-8 candidate images use the circular cutaway diorama treatment and that it found no visible flags, national symbols, badges, insignia, logos, watermarks, or readable text in those images. It also confirmed all remain held, source fidelity is unverified, and each still image is reused across establish/approach/hold rather than representing three independent shots. Its concrete mismatches were: w5-4 depicts an interpretive lab beyond the neutral set policy; w5-5 visibly includes an unidentifiable captive and unsupported cell location; w5-6 depicts figures at a threshold rather than a verified prisoner departure; w5-7 depicts a falling silhouette beside a railcar without a verifiable Steve likeness; and w5-8 depicts an unsupported chamber and props with no visible face. These findings do not authorize those settings or identities as canonical.

Direction for w5-5 through w5-8 now follows the visible candidate anchors and explicitly limits claims: no concealed-before/revealed-after claim for w5-5, no departure animation for w5-6, no asserted Steve identity or impact for w5-7, and no asserted Schmidt likeness or verified chamber for w5-8. All remain source-fidelity held with `NO_MODEL` camera evidence. w5-4's interpretive lab remains unresolved. The source-matched alternate images/states and genuine camera/geometry studies are still required.

The Antigravity check also confirmed the existing w6-12 correction: the image is only an intermediate portal-closure frame; the final closed state and valid R10 destinations remain missing. The audit is advisory and does not establish rights, film-frame fidelity, functioning interaction, sound approval, founder approval, or release readiness.

### w5-9 follow-up

After w5-9 was added, the same Antigravity conversation performed a separate read-only review of the final saved 1254×1254 candidate (`d75f956503d25e552ff3120b2d28a4365e4a888798915fb5c7fcc8212455a00f`) against R15, R10, the scene direction and the actual image. It confirmed the neutral slate contains only a dark concentric platform, central cyan/gold aperture and featureless coat-like silhouette; no room, aircraft, architecture, face, recognizable costume, flag, national symbol, logo, watermark or readable text was visible. It found the diorama style aligned and marked the candidate suitable as `ELIGIBLE_HOLD`, not for exclusion. Source fidelity, rights, identity, object binding, camera implementation and founder approval remain unresolved; the image is not WebGL evidence.
