"""Read-only audit of cinematic source and artwork coverage.

INDEXED means an image has passed the existing indexing workflow. It does not
establish founder approval. Panel counts represent proposed slot associations.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[1]


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def file_digest(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def audit(root=DEFAULT_ROOT, verify_hash=False):
    root = Path(root).resolve()
    contracts = read_json(root / "data/R15_scene_contracts.json")
    index = read_json(root / "docs/preproduction/CINEMATIC_INDEX.json")
    art = read_json(root / "docs/preproduction/CINEMATIC_ART_MAP.json")
    coverage = read_json(root / "docs/preproduction/CINEMATIC_COVERAGE.json")
    if art.get("version") != 1:
        raise ValueError("Unsupported art map version")
    events = set(contracts)
    indexed_events = set(index["events"])
    statuses = Counter()
    held_events, candidate_events, slots = set(), set(), set()
    missing, invalid, mismatches, unknown = set(), set(), set(), set()
    seen = set()
    duplicate_files = set()
    hash_events = defaultdict(set)
    for row in art["images"]:
        name = row["file"]
        if name in seen:
            duplicate_files.add(name)
        seen.add(name)
        statuses[row["status"]] += 1
        event = row.get("eventId")
        if event in events and row.get("sha256") and row.get("status") not in {"ARCHIVED_SUPERSEDED", "EXCLUDED_FIDELITY"}:
            hash_events[row["sha256"]].add(event)
        if event:
            if event not in events:
                unknown.add(event)
            elif row["status"] not in {"ARCHIVED_SUPERSEDED", "EXCLUDED_FIDELITY", "BLOCKED"}:
                candidate_events.add(event)
                if row["status"] == "HOLD_SOURCE_FIDELITY_REVIEW":
                    held_events.add(event)
                slots.update(s for s in row.get("slots", [])
                             if s in {f"{event}/{n}" for n in (1, 2, 3)})
        path = (root / name).resolve()
        if not path.is_relative_to(root):
            invalid.add(name)
        elif not path.is_file():
            missing.add(name)
        elif verify_hash and file_digest(path) != row.get("sha256"):
            mismatches.add(name)
    return {
        "sourceEvents": len(events),
        "indexedSourceEvents": len(indexed_events & events),
        "sourceEventsMissingFromIndex": sorted(events - indexed_events),
        "indexEventsOutsideSource": sorted(indexed_events - events),
        "sourceEventsWithImageCandidate": len(candidate_events),
        "sourceEventsWithoutImageCandidate": len(events - candidate_events),
        "sourceEventsOnFidelityHold": len(held_events),
        "imageStatuses": dict(sorted(statuses.items())),
        "proposedSlotAssociations": len(slots),
        "requiredPanelSlots": coverage["requiredPanelSlots"],
        "reportedApprovedPanels": coverage["approvedPanels"],
        "approvalNote": "Reported approval is not independently established by this audit.",
        "missingFiles": sorted(missing),
        "unsafePaths": sorted(invalid),
        "hashVerification": "performed" if verify_hash else "not requested",
        "hashMismatches": sorted(mismatches),
        "unknownSourceIds": sorted(unknown),
        "duplicateImagePaths": sorted(duplicate_files),
        "crossEventImageHashes": {digest: sorted(ids) for digest, ids in sorted(hash_events.items())
                                  if len(ids) > 1},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--verify-hash", action="store_true",
                        help="Read image bytes and verify recorded SHA-256 values")
    args = parser.parse_args()
    try:
        result = audit(args.root, args.verify_hash)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"Coverage audit failed: {exc}\n")
    print(json.dumps(result, indent=2))
    issues = ("missingFiles", "unsafePaths", "hashMismatches", "unknownSourceIds",
              "duplicateImagePaths", "crossEventImageHashes", "sourceEventsMissingFromIndex",
              "indexEventsOutsideSource")
    return int(any(result[key] for key in issues))


if __name__ == "__main__":
    raise SystemExit(main())
