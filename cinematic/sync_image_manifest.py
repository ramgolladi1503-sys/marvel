#!/usr/bin/env python3
"""Incrementally reconcile candidate links without discarding manifest history."""
import argparse
import csv
import hashlib
import io
import json
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "docs/preproduction/IMAGE_MANIFEST.csv"
MASTER = ROOT / "docs/preproduction/MASTER_STORYBOARD.json"
CONTRACTS = ROOT / "data/R15_scene_contracts.json"
EXCLUSIONS = ROOT / "cinematic/fidelity_exclusions.json"
SOURCE_HASH_PATHS = (
    "data/R15_scene_contracts.json",
    "docs/preproduction/CINEMATIC_INDEX.json",
    "docs/preproduction/MASTER_STORYBOARD.json",
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def render(manifest_text: str, master: dict, contracts: dict, source_hashes: dict,
           exclusions: list[dict] | None = None, root: Path = ROOT) -> tuple[str, dict]:
    reader = csv.DictReader(io.StringIO(manifest_text, newline=""))
    fields = reader.fieldnames
    if not fields:
        raise ValueError("Image manifest has no header")
    rows = list(reader)
    candidates = {}
    for event in master.get("events", []):
        eid = event.get("eventId")
        for asset in event.get("assets", {}).get("imageCandidates", []):
            key = (eid, asset.get("path"), asset.get("sha256"))
            if not all(key):
                raise ValueError(f"Incomplete master candidate record: {eid}")
            candidates[key] = (event, asset)

    candidate_events = {eid for eid, _, _ in candidates}
    excluded_by_path = {row["image"]: row for row in (exclusions or [])}
    kept = []
    existing = set()
    changed_policy = 0
    removed_stale_missing = 0
    excluded_candidates = 0
    for row in rows:
        eid = row.get("eventId")
        if (row.get("rowType") == "EVENT" and row.get("assetType") == "MISSING_IMAGE"
                and eid in candidate_events):
            removed_stale_missing += 1
            continue
        if row.get("assetType") == "IMAGE_CANDIDATE":
            key = (eid, row.get("assetPath"), row.get("assetSha256"))
            exclusion = excluded_by_path.get(row.get("assetPath"))
            if exclusion:
                if (exclusion.get("eventId") != eid or
                        exclusion.get("sha256") != row.get("assetSha256")):
                    raise ValueError(f"Fidelity exclusion identity mismatch: {eid}")
                row["assetType"] = "EXCLUDED_FIDELITY"
                row["assetStatus"] = "EXCLUDED_FIDELITY"
                row["reviewStatus"] = "VISUAL_FIDELITY_EXCLUDED"
                row["approvalStatus"] = "NOT_APPROVED"
                row["countsAsImage"] = "false"
                row["countsAsEventCoverage"] = "false"
                excluded_candidates += 1
                kept.append(row)
                continue
            existing.add(key)
            source = contracts.get(eid, {}).get("source", {})
            slate_only = str(source.get("visible_set_policy") or "").strip().lower().startswith(
                "neutral production slate only")
            expected = "false" if slate_only else "true"
            if row.get("countsAsImage") != expected or row.get("countsAsEventCoverage") != expected:
                row["countsAsImage"] = expected
                row["countsAsEventCoverage"] = expected
                if slate_only:
                    row["reviewStatus"] = "R15_NEUTRAL_SLATE_ONLY_AUDIT_ONLY"
                changed_policy += 1
        kept.append(row)

    added = 0
    for key, (event, asset) in candidates.items():
        if key in existing:
            continue
        eid, asset_path, asset_sha = key
        file_path = (root / asset_path).resolve()
        if not file_path.is_relative_to(root.resolve()) or not file_path.is_file() or sha(file_path.read_bytes()) != asset_sha:
            raise ValueError(f"Master candidate file/hash invalid: {eid}")
        source = contracts.get(eid, {}).get("source", {})
        if source.get("id") != eid:
            raise ValueError(f"Source ID mismatch: {eid}")
        detail = event.get("source", {}).get("sourceEventText") or ""
        slate_only = str(source.get("visible_set_policy") or "").strip().lower().startswith(
            "neutral production slate only")
        counts = "false" if slate_only else "true"
        kept.append({
            "rowType": "ASSET", "eventId": eid,
            "pathIds": ",".join(event.get("pathIds", [])),
            "timelineKind": event.get("source", {}).get("timelineKind", ""),
            "sourceId": eid, "sourceDetail": detail,
            "assetType": "IMAGE_CANDIDATE", "assetPath": asset_path,
            "assetSha256": asset_sha, "assetStatus": asset.get("status", "UNSPECIFIED"),
            "reviewStatus": ("R15_NEUTRAL_SLATE_ONLY_AUDIT_ONLY" if slate_only else asset.get("status", "REVIEW_REQUIRED")),
            "approvalStatus": "NOT_APPROVED", "countsAsImage": counts,
            "countsAsEventCoverage": counts, "missingAsset": "false",
            "panelIds": ",".join(p.get("panelId", "") for p in event.get("assets", {}).get("storyboardPanels", [])),
            "sourceDetailSha256": sha(detail.encode()),
            "sourceFileHashes": json.dumps(source_hashes, separators=(",", ":")),
        })
        added += 1

    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(kept)
    return output.getvalue(), {"candidateLinks": len(candidates), "added": added,
                               "removedStaleMissingRows": removed_stale_missing,
                               "policyRowsCorrected": changed_policy,
                               "excludedCandidatesRetained": excluded_candidates}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    original = MANIFEST.read_text(encoding="utf-8")
    master = json.loads(MASTER.read_text(encoding="utf-8"))
    contracts = json.loads(CONTRACTS.read_text(encoding="utf-8"))
    exclusions = json.loads(EXCLUSIONS.read_text(encoding="utf-8"))
    source_hashes = {name: sha((ROOT / name).read_bytes()) for name in SOURCE_HASH_PATHS}
    output, counts = render(original, master, contracts, source_hashes, exclusions)
    if args.check:
        if output != original:
            raise SystemExit("Image manifest is stale; review incremental changes, then run --write")
    elif output != original:
        fd, temp_name = tempfile.mkstemp(prefix=".IMAGE_MANIFEST.", dir=MANIFEST.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
                stream.write(output)
                stream.flush()
                os.fsync(stream.fileno())
            Path(temp_name).replace(MANIFEST)
        except BaseException:
            Path(temp_name).unlink(missing_ok=True)
            raise
    print(json.dumps({"status": "PASS", **counts}, indent=2))


if __name__ == "__main__":
    main()
