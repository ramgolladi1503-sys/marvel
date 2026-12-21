#!/usr/bin/env python3
"""Check both source rails, reciprocal navigation and direction fields."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
index = json.loads((root / "LOREVERSE_RELEASE_01/release-index.json").read_text())
events = index["events"]
errors = []
seen = set()
for path in index["paths"]:
    for rail in ("recapEventIds", "observationEventIds"):
        ids = path[rail]
        for i, eid in enumerate(ids):
            if eid not in events:
                errors.append(f"{path['id']} {rail} missing {eid}")
                continue
            if eid in seen:
                errors.append(f"duplicate rail event {eid}")
            seen.add(eid)
            continuity = events[eid]["continuity"]
            expected = {"previous": ids[i-1] if i else None,
                        "next": ids[i+1] if i+1 < len(ids) else None,
                        "return": path["id"]}
            for field, value in expected.items():
                if continuity.get(field) != value:
                    errors.append(f"{eid} {field} expected {value}")
for eid, event in events.items():
    if eid not in seen:
        errors.append(f"unreachable {eid}")
    direction = event["direction"]
    for field in ("camera", "interaction", "sound", "framing"):
        if not direction.get(field, {}).get("status"):
            errors.append(f"{eid} missing {field} status")
    camera = direction["camera"]
    if camera["status"] == "PROPOSED_REVIEW_REQUIRED" and not camera.get("proposal"):
        errors.append(f"{eid} missing proposed camera")
    if direction["interaction"].get("permissionUnit") != event["source"]["unit"]:
        errors.append(f"{eid} permission unit mismatch")
    for field in ("ambience", "sfx", "music", "timing", "transition"):
        if not direction["sound"].get(field):
            errors.append(f"{eid} missing sound {field}")
print(json.dumps({"paths": len(index["paths"]), "reachableEvents": len(seen),
                  "errors": len(errors), "examples": errors[:20]}, indent=2))
raise SystemExit(bool(errors))
