# Loreverse R16 — Ready-to-Paste Codex Session Handoff (Built-In `image_gen`)

## Paste this into a signed-in Codex session with built-in `image_gen`

```text
Continue Loreverse R16 diorama preproduction from verified commit 70f92ac3a789b156d13404ba75feb4e839f4764d on branch preprod/visual-wave-09-20261217 in /Users/madhuram/projects/Loreverse-working.

First verify:
1. git status -sb, git rev-parse HEAD, git ls-remote origin refs/heads/preprod/visual-wave-09-20261217, and df -h /System/Volumes/Data (stop write-heavy work if < 3 GiB free).
2. Read LOREVERSE_RELEASE_01/codex-wave1-manifest-r16.json and MASTER_CONTINUITY_HANDOFF.md.

Mission — use Codex's built-in first-party `image_gen` tool (NOT external OPENAI_API_KEY REST API, NOT paid API scripts):
- Generate reference-consistent 16:9 circular cutaway diorama anchors for the eligible unheld events in `LOREVERSE_RELEASE_01/codex-wave1-manifest-r16.json` (starting with the 1-2 missing anchors in w3, w4, w5, w10, w54.1, w8, w16, w39.1, w43.5, w1, then w49.1).
- For every event: inspect the listed `referenceImages` pixels first for wardrobe, architecture, palette, and lighting continuity. Do NOT imitate rejected/held art. Zero readable text, logos, flags, or photorealistic actor clones.
- Visually inspect every generated image against the source beat and adjacent anchors (pass >= 8/10 and zero hard fails). Preserve rejected outputs with SHA-256 and reasons.
- Integrate accepted anchors through the existing authorized R16 scripts (`LOREVERSE_RELEASE_01/reserve_existing_anchors.py` / `LOREVERSE_RELEASE_01/integrate_event_anchor.py` with Python `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3`), preserving `rights: UNVERIFIED` and `approval: NONE`.
- Do NOT touch or silently promote the 9 staged pilot candidates in `LOREVERSE_RELEASE_01/pilot-promotion-manifest-r16.json` (awaiting founder visual approval), and do NOT generate any GENERATION_HOLD, GENERATION_OR_EDITORIAL_HOLD, SAFETY_NO_RETRY, EDITORIAL_REPAIR_REQUIRED, or SOURCE_CLARIFICATION_HOLD event.
- After each unit batch: run `build_release.py --write`, `build_event_anchors.py`, `build_panel_dependencies.py`, `validate_event_anchors.py`, `validate_release.py`, `build_contact_sheets.py --check`, update `LOREVERSE_RELEASE_01/PROGRESS.md` and `MASTER_CONTINUITY_HANDOFF.md`, commit, push normally to `preprod/visual-wave-09-20261217`, and verify `git ls-remote`.
- Never force-push, delete caches/assets without approval, deploy, or publish.
```

## Provenance Evidence of the Historic Codex Mechanism
- `LOREVERSE_RELEASE_01/integrate_event_anchor.py:107` — records `tool='OpenAI image_gen built-in'` and copies generated image to `LOREVERSE_RELEASE_01/artwork/<eventId>-<name>-r1.png`.
- `LOREVERSE_RELEASE_01/integrate_generated_focus.py:74` — records `tool='OpenAI image_gen built-in'`.
- `LOREVERSE_RELEASE_01/integrate_visual_sequence.py:64,80` — records `tool='OpenAI image_gen built-in'`.
- `LOREVERSE_RELEASE_01/artwork-provenance.json` — `283` entries explicitly tagged `OpenAI image_gen` / Codex; `shot-studies.json` — `70/70` entries tagged `OpenAI image_gen built-in`.
- Local environment check: `/usr/local/bin/codex` (`codex-cli 0.180.0`) is installed, but **no `~/.codex` config/session directory or Codex Desktop app** exists here — so Codex's built-in `image_gen` tool is **not callable from Antigravity**.

## Division of Labor
- **In Antigravity (no Codex needed):** Full 205-unit Story Atlas (`story-atlas-prototype.html`), editorial/source repair (`47` items), geography enrichment (`1,486` unresolved events), manifest/QA validation, and built-in Nano Banana generation when its quota resets (`~2026-12-25T02:15Z`).
- **In signed-in Codex session:** High-throughput first-party `image_gen` diorama production using `codex-wave1-manifest-r16.json` + existing `integrate_event_anchor.py` workflow.
