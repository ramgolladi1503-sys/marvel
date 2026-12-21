#!/usr/bin/env python3
"""Reproduce primary blocker and artwork metric reconciliation from current inputs."""
import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read(path):
    return json.loads((ROOT / path).read_text())

def main():
    events = read("LOREVERSE_RELEASE_01/release-index.json")["events"]
    historic = read("docs/preproduction/CINEMATIC_INDEX.json")["events"]
    contracts = read("data/R15_scene_contracts.json")
    candidates = {eid for eid, row in historic.items() if row.get("art")}
    slate = {eid for eid, row in contracts.items()
             if row["source"].get("visible_set_policy", "").strip().lower().startswith("neutral production slate only")}
    held = {eid for eid, row in events.items() if row["artwork"]}
    groups = {i: [] for i in range(1, 7)}
    restriction_causes = collections.defaultdict(list)
    for eid, row in events.items():
        if row["status"] != "BLOCKED":
            continue
        codes = {b["code"] for b in row["blockers"]}
        if codes & {"NEUTRAL_SLATE_ONLY", "SOURCE_CLARIFICATION"}:
            category = 1
        elif codes & {"VISUAL_REVIEW_SKIPPED", "EXCLUDED_OR_UNVERIFIED_ART", "GENERATION_OR_EDITORIAL_BLOCK"}:
            category = 3
        elif codes & {"PROVENANCE_FAILURE", "VALIDATION_FAILURE"}:
            category = 5
        elif codes & {"MISSING_CAMERA", "MISSING_INTERACTION", "MISSING_SOUND"}:
            category = 4
        elif "SOURCE_AND_RIGHTS_REVIEW" in codes:
            category = 6
        elif "NO_ELIGIBLE_SCENE_ART" in codes:
            category = 2
        else:
            raise ValueError("Unclassified blocked event " + eid)
        groups[category].append(eid)
        if category == 1:
            source = contracts[eid]["source"]
            if "SOURCE_CLARIFICATION" in codes:
                cause = "EXPLICIT_CONTRACT_AMBIGUITY"
            elif not source.get("source_cue"):
                cause = "NO_BEAT_LEVEL_CUE_IN_CONTRACT"
            else:
                cause = "CUE_PRESENT_SLATE_HOLD_UNRESOLVED"
            restriction_causes[cause].append(eid)
    output = {
        "primaryBlockers": {i: {"count": len(ids), "examples": ids[:2]} for i, ids in groups.items()},
        "sourceRestrictionEvidence": {
            "note": "These are observable contract conditions. A slate policy alone does not establish a source or rights prohibition.",
            "causes": {k: {"count": len(v), "examples": v[:2]} for k, v in restriction_causes.items()},
            "explicitSourceOrRightsProhibitionsEstablished": "UNKNOWN",
            "next": "Examine cue-present slate holds first, then obtain beat-level passages for missing cues; retain all holds until reviewed."
        },
        "artworkReconciliation": {
            "indexedCandidateEvents": len(candidates),
            "indexedCandidateRecords": sum(len(v.get("art", [])) for v in historic.values()),
            "auditOnlySlateEvents": len(candidates & slate),
            "nonSlateCandidateEvents": len(candidates - slate),
            "nonSlateWithoutCurrentHeldArtwork": len((candidates - slate) - held),
            "currentHeldFromIndexedEvents": len(held & candidates),
            "currentHeldOutsideIndexedEvents": len(held - candidates),
            "currentHeldEvents": len(held),
            "heldSlateEvents": len(held & slate),
        },
    }
    print(json.dumps(output, indent=2))

if __name__ == "__main__":
    main()
