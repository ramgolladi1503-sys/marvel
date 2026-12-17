"""Import explicitly visually screened scene candidates as fidelity-held artwork."""
import argparse
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = Path("docs/preproduction/cinematic-art/generated-20261218-scenes/diorama")


def read(path):
    return json.loads(path.read_text())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def prepare(root, ids):
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("Provide unique, explicitly reviewed event IDs")
    contracts = read(root / "data/R15_scene_contracts.json")
    index = read(root / "docs/preproduction/CINEMATIC_INDEX.json")["events"]
    blocked = read(root / "cinematic/blocked-scenes.json")
    policy = read(root / "cinematic/art_policy.json")
    destination = root / DEST
    rows = read(destination / "provenance.json")
    existing_hashes = set(read(root / "cinematic/reviewed-art.json").values())
    existing_hashes.update(policy["blockedSha256"])
    additions = []
    for eid in ids:
        if not all(c.isalnum() or c in ".-" for c in eid) or eid not in contracts or eid in blocked:
            raise ValueError("Unknown or blocked event: " + eid)
        if index[eid].get("art") or any(row.get("eventId") == eid for row in rows):
            raise ValueError("Event already indexed: " + eid)
        folder = root / "docs/preproduction/held-candidates" / ("20261218-scene-" + eid)
        manifest = read(folder / "manifest.json")
        image = (folder / manifest.get("image", eid + ".png")).resolve()
        target = destination / (eid + ".png")
        if not image.is_relative_to(root.resolve()) or not image.is_file() or target.exists():
            raise ValueError("Invalid image path: " + eid)
        source = contracts[eid]["source"]
        sha = digest(image.read_bytes())
        if (manifest["eventId"] != eid or manifest["sourceDetail"] != source["source_detail"]
                or manifest["sourcePage"] != source["source_page"]
                or manifest["sourceDetailSha256"] != digest(source["source_detail"].encode())
                or manifest["sha256"] != sha or sha in existing_hashes
                or str(image.relative_to(root.resolve())) in policy["blockedPaths"]):
            raise ValueError("Source, image or policy mismatch: " + eid)
        existing_hashes.add(sha)
        row = dict(eventId=eid, file=target.name, flagReview="PASS",
                   status="SOURCE_FIDELITY_REVIEW_REQUIRED", prompt=manifest["prompt"],
                   sourceNote=manifest["limitations"], sourcePage=manifest["sourcePage"],
                   sourceDetail=manifest["sourceDetail"], sourceDetailSha256=manifest["sourceDetailSha256"])
        additions.append((image, target, row))
    return rows, additions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviewed", nargs="+", required=True, help="IDs whose final images were visually screened")
    parser.add_argument("--apply", action="store_true", help="Write links and provenance after validation")
    args = parser.parse_args()
    rows, additions = prepare(ROOT, args.reviewed)
    if args.apply:
        linked = []
        try:
            for image, target, row in additions:
                os.link(image, target)
                linked.append(target)
                rows.append(row)
            manifest = ROOT / DEST / "provenance.json"
            temp = manifest.with_suffix(".json.new")
            temp.write_text(json.dumps(rows, indent=2) + "\n")
            temp.replace(manifest)
        except Exception:
            for target in linked:
                target.unlink(missing_ok=True)
            raise
    print(json.dumps({"mode": "applied" if args.apply else "dry-run",
                      "events": [row["eventId"] for _, _, row in additions]}))


if __name__ == "__main__":
    main()
