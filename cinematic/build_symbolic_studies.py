"""Index reviewed symbolic studies separately from scene artwork."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = "docs/preproduction/SYMBOLIC_STUDIES.json"


def read(path):
    return json.loads(path.read_text())


def build(root=ROOT):
    contracts = read(root / "data/R15_scene_contracts.json")
    blocked = read(root / "cinematic/blocked-scenes.json")
    reviews = read(root / "cinematic/symbolic_study_reviews.json")
    policy = read(root / "cinematic/art_policy.json")
    studies = {}
    for manifest in sorted((root / "docs/preproduction/held-candidates").glob("20261218-*symbolic*/manifest.json")):
        row = read(manifest)
        eid = row["eventId"]
        if eid not in reviews:
            continue
        source = contracts[eid]["source"]
        review = reviews[eid]
        image = (manifest.parent / row.get("image", eid + ".png")).resolve()
        if not image.is_relative_to(root.resolve()) or eid in blocked or eid in studies:
            raise ValueError("Ineligible symbolic study: " + eid)
        relative = str(image.relative_to(root.resolve()))
        digest = hashlib.sha256(image.read_bytes()).hexdigest()
        detail_hash = hashlib.sha256(source["source_detail"].encode()).hexdigest()
        if (digest != row["sha256"] or digest != review["sha256"] or
                digest in policy["blockedSha256"] or relative in policy["blockedPaths"] or
                row["sourceDetail"] != source["source_detail"] or
                row["sourcePage"] != source["source_page"] or row["sourceDetailSha256"] != detail_hash):
            raise ValueError("Symbolic study provenance mismatch: " + eid)
        studies[eid] = {"file": relative, "sha256": digest, "unit": source["unit"],
                        "note": review["note"], "status": "SYMBOLIC_ONLY", "approval": "NONE"}
    if set(studies) != set(reviews):
        raise ValueError("Missing reviewed symbolic studies")
    return {"scope": "Symbolic concepts only. Excluded from scene artwork coverage.", "studies": studies}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = json.dumps(build(), indent=2, ensure_ascii=False) + "\n"
    path = ROOT / OUTPUT
    if args.check:
        if not path.exists() or path.read_text() != result:
            raise SystemExit("Symbolic study index is stale")
    else:
        path.write_text(result)
    print("Symbolic study index ready")


if __name__ == "__main__":
    main()
