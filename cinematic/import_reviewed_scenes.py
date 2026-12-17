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


def prepare(root, ids, revisions=None):
    revisions = revisions or {}
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("Provide unique, explicitly reviewed event IDs")
    if set(revisions) - set(ids) or len(set(revisions.values())) != len(revisions):
        raise ValueError("Revision directories must be unique and belong to reviewed IDs")
    root = root.resolve()
    contracts = read(root / "data/R15_scene_contracts.json")
    index = read(root / "docs/preproduction/CINEMATIC_INDEX.json")["events"]
    blocked = read(root / "cinematic/blocked-scenes.json")
    policy = read(root / "cinematic/art_policy.json")
    destination = root / DEST
    rows = read(destination / "provenance.json")
    exclusions = read(root / "cinematic/fidelity_exclusions.json")
    excluded = {row["image"]: row for row in exclusions}
    existing_hashes = set(read(root / "cinematic/reviewed-art.json").values())
    existing_hashes.update(policy["blockedSha256"])
    existing_hashes.update(row["sha256"] for row in exclusions)
    existing_hashes.update(digest((destination / row["file"]).read_bytes()) for row in rows)
    held_root = (root / "docs/preproduction/held-candidates").resolve()
    used_folders = set()
    additions = []
    for eid in ids:
        if not all(c.isalnum() or c in ".-" for c in eid) or eid not in contracts or eid in blocked:
            raise ValueError("Unknown or blocked event: " + eid)
        prior = [row for row in rows if row.get("eventId") == eid]
        event_exclusions = [r for r in exclusions if r["eventId"] == eid]
        if event_exclusions and eid not in revisions:
            raise ValueError("Excluded event requires an explicit revision directory: " + eid)
        if index[eid].get("art") or (prior and eid not in revisions):
            raise ValueError("Event already indexed: " + eid)
        superseded = []
        if eid in revisions:
            name = revisions[eid]
            if not name or Path(name).name != name or name == "20261218-scene-" + eid:
                raise ValueError("Provide a separate candidate directory: " + eid)
            superseded = event_exclusions
            if not superseded:
                raise ValueError("No fidelity exclusion to revise: " + eid)
            for row in prior:
                path = (destination / row["file"]).resolve()
                rel = str(path.relative_to(root))
                if (rel not in excluded or excluded[rel]["eventId"] != eid
                        or digest(path.read_bytes()) != excluded[rel]["sha256"]):
                    raise ValueError("Prior artwork is not an intact exclusion: " + eid)
        else:
            name = "20261218-scene-" + eid
        folder = (held_root / name).resolve()
        if folder.parent != held_root or folder in used_folders:
            raise ValueError("Candidate directory must be a unique direct child: " + eid)
        used_folders.add(folder)
        manifest_path = (folder / "manifest.json").resolve()
        if manifest_path.parent != folder:
            raise ValueError("Invalid manifest path: " + eid)
        manifest = read(manifest_path)
        if manifest.get("status") == "EXCLUDED_FIDELITY":
            raise ValueError("Candidate explicitly excluded: " + eid)
        image_name = manifest.get("image", eid + ".png")
        image = (folder / image_name).resolve()
        if (Path(image_name).name != image_name or image.parent != folder
                or image.suffix.lower() != ".png" or not image.is_file()):
            raise ValueError("Invalid image path: " + eid)
        source = contracts[eid]["source"]
        sha = digest(image.read_bytes())
        target = destination / (eid + ("-r" + sha[:16] if eid in revisions else "") + ".png")
        if target.exists() or str(target.relative_to(root)) in policy["blockedPaths"]:
            raise ValueError("Invalid or existing destination: " + eid)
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
        if eid in revisions:
            row["revisionCandidate"] = str(folder.relative_to(root))
            row["supersedesExcluded"] = [r["image"] for r in superseded]
        additions.append((image, target, row))
    return rows, additions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviewed", nargs="+", required=True, help="IDs whose final images were visually screened")
    parser.add_argument("--revision", action="append", default=[], metavar="EVENT=DIRECTORY",
                        help="Separate held-candidates directory for an excluded event; repeat per event")
    parser.add_argument("--apply", action="store_true", help="Write links and provenance after validation")
    args = parser.parse_args()
    revisions = {}
    for item in args.revision:
        eid, sep, folder = item.partition("=")
        if not sep or not folder or eid in revisions:
            parser.error("Each revision must be a unique EVENT=DIRECTORY")
        revisions[eid] = folder
    rows, additions = prepare(ROOT, args.reviewed, revisions)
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
