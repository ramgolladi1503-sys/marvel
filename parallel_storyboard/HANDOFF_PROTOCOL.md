# Loreverse parallel storyboard handoff protocol

Status: active coordination contract. This file does not certify scene completion.

## Ownership
- Codex owns visual image generation, visual reviews, image indexes and integration into its production branch.
- ChatGPT owns additive scene-context, progression, camera and sound cue proposals on `preprod/storyboard-parallel`.
- The source Bible and existing stable event IDs remain authoritative.
- Founder owns final approval. Neither worker may imply approval.

## Integration
- Poll `origin/preprod/storyboard-parallel` every 30 minutes **if the Codex process is active**, and at the end of each completed image batch.
- Fetch only; do not interrupt ongoing image generation or pause to wait for updates.
- Import **new, complete, committed** files under `parallel_storyboard/exports/` only; ignore drafts and coordination notes.
- Track the last imported source commit in `parallel_storyboard/INTEGRATION_STATE.json` on the Codex branch (not on the contributor branch).
- Import idempotently by source commit + event ID; don't reimport unchanged content.
- Validate source IDs, narrative chronology, cue schemas and conflicts only for changed events; run broad reconciliation at a normal batch checkpoint.
- Never overwrite Codex-owned image manifests, source registries, reviewed image statuses, or founder decisions.
- If a scene has conflicting source evidence, leave existing content unchanged and record the conflict for the next checkpoint.
- If there is no new complete export, continue image work without waiting.
- Keep integration commits separate and traceable to the contributor commit.
- Do not merge the whole branch into the Codex branch; import only completed additive files.

## Contributor export format
Each finished batch gets `parallel_storyboard/exports/batch-XXXX/` with:
- `scene_contracts.json` — array of stable-ID scene records with source references, narrative context, previous/next links, camera and sound directions; image references optional and explicitly unresolved when absent.
- `manifest.json` — source commit parent, batch ID, event IDs, counts, schema version, and completion status `READY_FOR_IMPORT`.
- `README.md` — source limitations, scope, conflicts, and validation summary.
Draft work must stay outside `exports/`.

## Non-goals
No new WebGL worlds, GLBs, website implementation, image generation on this branch, automatic founder approval, or fabricated source citations.

## First next action
Read authoritative source event records and story graph before authoring scene contracts. Publish a small validated batch first, then scale to nonoverlapping event ranges.
