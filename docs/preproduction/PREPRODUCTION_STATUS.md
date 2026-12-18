# Loreverse pre-production status

**Status: PASS structural validation; founder review and source/rights gates remain open. This is a private illustrated storyboard package, not the final website.**

Checkpoint: `preprod/visual-wave-09-20261217` at `618ca9ed220fa57048e6b6ddad002d52b9a812d4`. Generated 2026-12-18T14:54:29+05:30.

## Coverage

| Measure | Current evidence |
|---|---:|
| Story paths | 205 |
| Source event contracts | 2139 |
| Required storyboard panel slots | 6417 |
| Events with held candidate links, including audit-only | 1176 |
| Events with effective scene image candidates under R15 policy | 502 |
| Events with audit-only candidates under slate-only policy | 674 |
| Panel associations for effective scene-image candidates | 1506 |
| Panel associations for audit-only slate-policy candidates | 2022 |
| Image candidate records, including alternatives | 1223 |
| Events without a permitted indexed scene image | 1637 |
| Separate neutral production slates; not scene art | 1590 |
| Events with neither scene image nor slate | 47 |
| Manual editorial/source clarification | 36 |
| Explicitly blocked | 8 |
| Safety no-retry | 3 |
| Camera cue records | 2139 |
| Events with bounded 2D crop proposals linked to held panel hashes | 502 |
| Camera proposals requiring review | 493 |
| Camera cues requiring source clarification | 1646 |
| Sound cue records | 2139 |
| Website screen states / transitions | 36 / 107 |
| Approved images / panels | 0 / 0 |

The current image queue has 0 generation-ready jobs and 0 direction-required jobs. 208 queue rows are already held candidates; they are not counted as new event coverage. Unresolved source, safety and R15 slate-only restrictions were not bypassed. The 2D crop proposals remain unapproved and apply only to the exact held panel image hashes; they do not imply camera or image acceptance.

## Deliverables

- [Master illustrated storyboard Bible, Markdown](MASTER_STORYBOARD.md) and [machine-readable contracts](MASTER_STORYBOARD.json).
- [Interactive storyboard review viewer](MASTER_STORYBOARD.html) and [illustrated PDF](MASTER_STORYBOARD.pdf).
- [Image-to-event manifest](IMAGE_MANIFEST.csv), [camera cues](CAMERA_CUES.json), [sound cues](SOUND_CUES.json), and [story graph](STORY_GRAPH.json).
- [Master artifact index](MASTER_INDEX.json) and [machine-readable validation](PREPRODUCTION_VALIDATION.json).

## Remaining acceptance work

- Founder review of the complete story, image/status exceptions, camera and sound direction.
- Resolve source fidelity, rights and likeness clearance for all held candidates.
- Review/accept the 901 neutral treatments; editorially resolve 46 unbuilt scenes and retain the 8 blocked plus 2 no-retry cases as explicit exceptions unless their source status changes.
- Certify camera cues against available images and confirm all transition/continuity choices.
- Confirm the private HTML/PDF review package is usable and accept the final storyboard before post-production assembly.

See [PREPRODUCTION_VALIDATION.json](PREPRODUCTION_VALIDATION.json) for per-check evidence and hashes. Passing structural checks does not mean pre-production is complete.
