"""Inventory preserved image candidates by source event.

This measures saved candidate files, not provider generation attempts. Failed,
discarded, or unrecorded generations cannot be reconstructed from manifests.
"""
import json
import argparse
from datetime import date
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAVED_ROOTS = (
    ROOT / "docs/preproduction/held-candidates",
    ROOT.parent / "Loreverse-checkpoints",
)
OUTPUT = ROOT / "docs/preproduction/CANDIDATE_HISTORY_AUDIT.json"


def build_report():
    by_event = defaultdict(list)
    manifests_seen = 0
    for base in SAVED_ROOTS:
        if not base.exists():
            continue
        for path in sorted(base.rglob("manifest.json")):
            # Only checkpoint wave packages from the shared checkpoint root.
            if base.name == "Loreverse-checkpoints" and not path.parent.name.startswith("next-art-wave-"):
                continue
            try:
                data = json.loads(path.read_text())
            except (OSError, json.JSONDecodeError):
                continue
            records = data.get("records", [])
            if not isinstance(records, list):
                continue
            manifests_seen += 1
            for record in records:
                if not isinstance(record, dict):
                    continue
                event_id = record.get("eventId") or record.get("id")
                if not event_id:
                    continue
                image = record.get("file") or record.get("filename") or record.get("image")
                digest = record.get("sha256") or record.get("imageSha256")
                by_event[event_id].append({
                    "manifest": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                    "image": image,
                    "sha256": digest,
                    "disposition": record.get("decision") or record.get("approval") or record.get("status"),
                })

    events = {}
    for event_id, records in sorted(by_event.items()):
        hashes = {r["sha256"] for r in records if r["sha256"]}
        events[event_id] = {
            "savedManifestEntries": len(records),
            "uniqueHashedImages": len(hashes),
            "entries": records,
        }
    counts = [row["uniqueHashedImages"] for row in events.values()]
    report = {
        "status": "INVENTORY_ONLY",
        "generatedAt": date.today().isoformat(),
        "scope": "Preserved manifests under indexed held candidates and next-art-wave checkpoint folders",
        "manifestsScanned": manifests_seen,
        "sourceEventsWithSavedCandidates": len(events),
        "sourceEventsWithOneSavedImage": sum(n == 1 for n in counts),
        "sourceEventsWithMultipleDistinctSavedImages": sum(n > 1 for n in counts),
        "sourceEventsWithFiveOrMoreDistinctSavedImages": sum(n >= 5 for n in counts),
        "sourceEvents": events,
        "limitations": [
            "This counts distinct hashes recorded in preserved manifests, not total image-generation attempts.",
            "Failed requests, overwritten outputs, and discarded candidates without manifests are not observable.",
            "A saved image count does not establish source fidelity, image quality, rights, or approval.",
            "Images remain held unless a separate approval record states otherwise.",
        ],
    }
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = json.dumps(build_report(), indent=2) + "\n"
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_text() != data:
            raise SystemExit("Candidate history audit is stale")
    else:
        OUTPUT.write_text(data)
    report = json.loads(data)
    print(json.dumps({k: v for k, v in report.items() if k != "sourceEvents"}, indent=2))


if __name__ == "__main__":
    main()
