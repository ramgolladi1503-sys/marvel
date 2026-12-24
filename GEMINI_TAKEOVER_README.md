# LOREVERSE — PROJECT README & AI TAKEOVER HANDOFF
**Audience:** Gemini, Codex, or any successor engineering/creative agent  
**Purpose:** Resume the *existing* Loreverse project without restarting research, weakening safety gates, or confusing UI completeness with finished visual storytelling.  
**Repository:** `ramgolladi1503-sys/marvel`  
**Active working branch at handoff:** `preprod/visual-wave-09-20261217`  
**Prepared:** 2026-12-24. This document is a handoff, not a claim that the entire local workspace was inspected. Re-read authoritative files before each production batch.

## 1. The vision: what are we building?
Loreverse is a **private, source-linked, interactive cinematic storyboard and visual story atlas** for a Marvel-centered story universe. It is a preproduction/director-review experience: a visitor selects a story, advances through events, sees the **actual central narrative action illustrated** as a cinematic still or sequence, and can inspect its source, context, camera direction, transitions and optional sound. It is **not** currently a public entertainment product, a released film, a completed 3D game, or a request to build a new website from scratch.

The current preferred visual language is **2D circular-diorama cinematic artwork** with purposeful composition, restrained camera scale/crops, dissolves, clear story progression, and consistent continuity. Earlier 3D/WebGL spatial studies are historical, incomplete experiments; preserve them but do not let them replace the active 2D storyboard mission. Do not substitute text-only slates, generic scenery, or a browser PASS for completed illustration.

The source universe contains **2,139 events across 205 indexed story paths**. The storyboard has **6,417 panel positions** (typically three proposed frames per event). These are different units of work:
- **Verified distinct event anchor:** one source-supported, visually reviewed image depicting the event's *central beat*. An anchor is provisional, not founder or rights approval.
- **Panel association:** a panel position linked to an image; several panels can use the same still/crop. This is **not** proof of multiple distinct narrative beats.
- **Distinct additional beat:** a separate visual action or meaningful story state, beyond the anchor, with continuity and its own review.
- **Complete story path:** narrative sequence with suitable distinct images, continuity, viewer behavior, and relevant approvals; a working navigation test alone is insufficient.

Examples: three crops of America transporting Strange through a portal are **one depicted action**, not three unique beats. A character before breaking a backboard and the resulting broken backboard may represent two different beats when independently illustrated and verified.

## 2. Current verified repository baseline (read this first)
At the time this handoff was written, the **remote active-branch** files `LOREVERSE_RELEASE_01/event-anchor-index.json` and `event-anchor-queue.json` reported:
- **2,139 total events**
- **595 anchored events / 595 distinct anchor images** (~27.8%)
- **1,544 events not yet anchored** (derived: 2,139 minus 595)
- Queue states: **595 ANCHORED**, **49 GENERATION_HOLD**, **119 PREFLIGHT_REQUIRED**, **46 EDITORIAL_REPAIR_REQUIRED**, **39 GENERATION_OR_EDITORIAL_HOLD**, **1,290 INDIVIDUAL_PREFLIGHT_REQUIRED**, **1 SOURCE_CLARIFICATION_HOLD**.
- **Rights: UNVERIFIED; founder approval: NONE.**

**These counts are a snapshot, not immutable truth.** Another local Codex/Gemini session may be ahead, have uncommitted files, or push a newer commit. On takeover, fetch the remote, inspect local HEAD, status and relevant manifests, and reconcile counts before writing. Do not reset, force-push, or discard an uncommitted production batch. The last count explicitly reported in the older chat was 544, but the remote manifest had already advanced to 595 when this document was prepared. **Never regress to 544.**

Panel associations have been reported as 2,728 in an older checkpoint; this is **stale** and must be recomputed from the current authoritative release data rather than repeated as a current fact. Likewise, disk free space has fluctuated (1–19 GiB in earlier logs); measure again on the actual Mac before image generation.

## 3. What has been accomplished
1. The full **2,139-event source/event corpus** and **205 story-path structure** exist; navigation, editorial records, source-linked story context, and review interfaces have been developed.
2. A working private **cinematic review hub**, atlas, director desk, sound review, art map, checkpoint viewer, and release viewer exist. See `README.md` and `cinematic/README.md` for actual entrypoints and tests.
3. A source-to-event-to-image review pipeline records **image SHA-256**, source evidence, visible action observations, provenance, interpretation caveats, restrictions and review decisions. It rejects images whose central action, identity, location or continuity mismatches the source.
4. Production moved beyond merely associating images with panels to **individually verified event anchors**. The remote queue currently reports 595.
5. Some new generated images have passed visual and browser review; other existing artwork has been reused when it depicts the required action. Failed generations, rejected images, held candidates and provider capacity failures are recorded rather than silently treated as success.
6. Local release and browser validation have passed on earlier checkpoints. **Re-run on the actual current commit; a past PASS does not validate subsequent edits.**
7. Historical WebGL/3D experiments, source packages and creative-direction materials are preserved for reference; they are not production approval.

## 4. Where to look — authoritative artifacts
| Path | Why it matters |
| --- | --- |
| `README.md` | Repository overview and local review entrypoints |
| `cinematic/README.md` | Current 2D art pipeline, build/validation, review semantics |
| `docs/PRODUCTION_BIBLE.md` | Production vision, story and directing background; reconcile with newer R16 records |
| `handoff/README.md` and `handoff/INPUTS.json` | Original briefs, input provenance and archive requirements |
| `LOREVERSE_RELEASE_01/event-anchor-index.json` | Accepted provisional event-anchor records, hashes, sources, observations |
| `LOREVERSE_RELEASE_01/event-anchor-queue.json` | Current event-by-event next-action state and holds |
| `LOREVERSE_RELEASE_01/event-anchor-decisions.json` | Decisions and reasons; do not erase rejected/held history |
| `LOREVERSE_RELEASE_01/visual-coverage-verification.json` | Image-to-panel visual evidence and continuity |
| `LOREVERSE_RELEASE_01/artwork-provenance.json` | Image origins and review/provenance |
| `LOREVERSE_RELEASE_01/visual-quality-review.json` (check exact tracked spelling) | Per-image quality review |
| `LOREVERSE_RELEASE_01/panel-dependencies.json` | Dependencies between panel positions and artwork |
| `LOREVERSE_RELEASE_01/release-index.json` | Release/viewer mapping |
| `LOREVERSE_RELEASE_01/study-direction.json` | Camera/editorial direction, focus, reveal, ambience |
| `LOREVERSE_RELEASE_01/visual-preflight-batch-*.json`, `visual-existing-review-batch-*.json`, `visual-generation-batch-*.json` | Batch-specific preflight, decisions, holds and generation evidence |
| `cinematic/art_policy.json` | Excluded image hashes/paths and visible-set rules |
| `docs/preproduction/cinematic-art/` | Generated/reviewed diorama assets; may be large |
| `docs/preproduction/CINEMATIC_COVERAGE.json` | Older/parallel cinematic coverage; reconcile definitions before comparing |

The source archives mentioned in `handoff/README.md` may exist **outside Git**. Do not assume Git alone contains every recovery asset. Check file hashes and availability.

## 5. Non-negotiable review and governance
- Preserve the established **R15/R16** rules, repository instructions and existing hold decisions. Read local `AGENTS.md` files if present; this handoff does not override them.
- **R16 PROVISIONAL_INTERPRETIVE_ART:** interpret staging, camera, light, expression and inessential props *only when the central source-backed action is clear*. Never invent core plot events, decisive props, chronology, character actions or unsupported locations.
- Source-first and image-first **both** matter: confirm event membership and credible source; visually inspect actual image bytes and the central beat; verify hash, restrictions and continuity.
- Respect **SAFETY_NO_RETRY**, provider safety holds, explicit asset exclusions, neutral-slate-only restrictions, blocked hashes and national-flag restrictions. A rate-limit HTTP 429 is a capacity block, **not** permission to bypass a safety hold.
- **Rights UNVERIFIED and founder approval NONE** remain unchanged unless independently documented authorization is obtained. A local viewer PASS is not clearance for public release.
- Do not reuse one image or a crop as proof of several *distinct* actions. Do not count a generic character portrait or setting as an anchor for an action it does not depict.
- Do not rewrite history to improve metrics; record rejected attempts and reasons.
- No publishing, deployment, rights assertions, protected-branch changes, history rewrites, force-pushes or destructive cleanup without authorization.

## 6. Production procedure for the successor LLM
**A. Establish state**
1. Attach to the correct local working copy, historically `/Users/madhuram/projects/Loreverse-working`. Confirm `pwd`, branch, `git status`, `git log`, remote, and available Data-volume space (`df -h .`). Inspect for uncommitted work before any checkout, pull or update.
2. Fetch the remote safely; compare local and remote SHA; reconcile local uncommitted/unsynced batches. **Never overwrite another agent's live work.** Coordinate ownership if Codex and Gemini run concurrently.
3. Read the latest index, queue, decisions, restrictions, batch reviews, source records and any repo agent instructions. Compute anchor and panel metrics from source-of-truth files.

**B. Select work**
4. Work from the **current queue**, not old chat examples. Prefer genuinely unanchored events with a clear source-supported action and available candidate art.
5. Reuse existing art only when the exact image passes visual/source/identity/location/continuity checks. Do not repeatedly review finalized holds without new evidence.
6. For genuinely missing eligible art, run **individual event preflight** and prepare an action-specific cinematic prompt. Check restrictions before generation.
7. Use bounded batches and independent agent responsibilities; avoid repeated broad web research for already sourced events and avoid full release rebuild after every single candidate.
8. If generation hits rate limits, log capacity evidence and work on unrelated eligible tasks; never retry-loop. If safety blocked, honor the hold.

**C. Accept and validate**
9. Review generated or existing art at full resolution, verify exact bytes/hash, central beat, exclusions, continuity and provenance. Record the image and why it qualifies; hold mismatches.
10. Update all necessary event-anchor, queue, provenance, panel, quality, direction and release records **atomically/coherently**. Distinguish primary anchors from independent follow-on beats.
11. Run repository-specific anchor and release validators and relevant browser checks. Read actual script help/README first rather than inventing commands. The `cinematic/README.md` documents `../.venv/bin/python cinematic/validate.py`, `cinematic/audit_art.py`, `cinematic/test_atlas.py` and other rebuild commands; use the scripts appropriate to the current R16 release.
12. Preserve failure evidence; avoid leaving temporary Chrome profiles inside the tracked release tree. Never delete a browser profile while its process is active or if it contains unique evidence.

**D. Checkpoint and continue**
13. Commit validated, relevant production assets and records in bounded checkpoints. **Push only when the user's current instruction authorizes pushing**; this handoff's publication is not a standing instruction to push all future production work. When pushing, confirm the actual remote SHA, not only a stale remote-tracking ref.
14. Report: starting/ending distinct anchors; added anchors; newly generated accepted images; distinct additional beats; actual panel associations; rejected/held reasons; validations; disk space; commit/push status; next eligible batch.
15. Continue through the queue. Do not declare victory at a round number or after producing more audit reports.

## 7. What remains
- **1,544 events still lack verified distinct anchor images** in the remote snapshot.
- Most of the unanchored queue requires **individual preflight** (1,290), plus explicit generation/editorial holds. These are *not* automatically approved image-generation targets.
- Build genuinely **distinct additional visual beats** across the 6,417 panel positions, not merely three crops of one still. Recompute the latest active panel-association metric.
- Ensure **within-event and across-event visual continuity**: characters, costumes, lighting, geography, time, shot progression, cause/effect, and transitions.
- Validate complete **205-path visual storytelling**. A browser PASS on 205 navigable paths does not mean 205 visually complete paths.
- Resolve source ambiguities, image mismatches, policy exclusions, generator safety blocks, capacity and storage limitations.
- Complete formal likeness/IP/rights review and founder approvals **before any public release**. These remain unverified.
- Keep the local Mac lightweight: reuse files, limit cache/build output, verify unique recovery snapshots before any cleanup. Never assume an external volume has space without measuring.

## 8. Examples of correct decisions
**Accept with caveat:** The source says America transports Strange; an image clearly depicts two figures crossing a portal. Mark interpretive environment/staging, not invented canonical geography. Three crops remain one narrative action.

**Reject/hold:** An image shows Bob in a bedroom when the source event specifically concerns emergence from a suspended-animation pod. Similar character identity is insufficient; the decisive location/action is wrong.

**Correct generation:** A portal scene with a permanent stone arch misstates the intended transient portal; reject it, retain evidence, and accept a corrected scene only after review.

**Provider hold:** If a requested scene is safety-blocked, keep its `SAFETY_NO_RETRY` restriction; do not paraphrase prompts to evade it. If a different scene returns HTTP 429, record a capacity block and move on.

## 9. Gemini takeover acceptance checklist
A successor agent is ready to work only when it can answer:
- Which exact branch, HEAD SHA and dirty files am I operating on?
- What is the current authoritative anchored count, queue distribution and panel-association count?
- Which source and exact image bytes support the next selected event?
- Which R15/R16 policy, safety, exclusion and rights gates apply?
- What will make this image a **distinct central narrative beat** rather than a generic illustration or repeated crop?
- Which validation scripts and browser checks apply to this specific change?
- What was committed, what was pushed, and what remains uncommitted?
- What is the next eligible action that produces **new visual storytelling**, not another duplicate audit?

**Success criterion:** A coherent, source-backed cinematic storyboard covering the intended universe with distinct illustrated narrative actions, continuity and honest provenance. Until rights and founder approval exist, it remains **private preproduction**.
