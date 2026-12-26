#!/usr/bin/env python3
"""Non-mutating verifier for incoming Codex candidate diorama packages (R22).
Checks every candidate's canonical eventId, full SHA-256, dimensions, aspect ratio,
sourceDetailSha256, hold/blocked/exception registers, legacy skips, and existing anchor state.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "LOREVERSE_RELEASE_01"

EMPTY_RESPONSE_GATED = {"w3-s4", "w10-3", "w45.1-6", "w41.5-6"}
SUPERSESSION_GATED = {"w43.5-3", "w49.5-4"}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description="Verify a Codex candidate package JSON manifest without mutating canonical files.")
    p.add_argument("manifest", type=Path, help="Path to Codex candidate package manifest JSON")
    p.add_argument("--base-dir", type=Path, default=ROOT, help="Base directory for relative image paths")
    args = p.parse_args()

    doc = json.loads(args.manifest.read_text())
    candidates = doc.get("candidates") or doc.get("items") or []
    rel = json.loads((OUT / "release-index.json").read_text())["events"]
    idx = json.loads((OUT / "event-anchor-index.json").read_text())["events"]
    gh = {r["eventId"] for r in json.loads((OUT / "generation-holds.json").read_text())}
    bs = set(json.loads((ROOT / "cinematic/blocked-scenes.json").read_text()))
    ex = {r["eventId"] for r in json.loads((ROOT / "cinematic/source_audit_policy.json").read_text())["eventExceptions"]}

    results = []
    seen_eids = set()
    fail_count = 0
    for c in candidates:
        eid = c.get("eventId", "")
        errors, warnings = [], []
        if not eid or eid not in rel:
            errors.append(f"UNKNOWN_EVENT_ID:{eid}")
        else:
            if eid in seen_eids:
                errors.append("DUPLICATE_CANDIDATE_EVENT_ID")
            seen_eids.add(eid)
            if eid in idx:
                errors.append("ALREADY_ANCHORED_IN_CANONICAL_INDEX")
            if eid in gh:
                errors.append("GENERATION_HOLD")
            if eid in bs:
                errors.append("BLOCKED_SCENE")
            if eid in ex:
                errors.append("SOURCE_AUDIT_EXCEPTION")
            if eid in EMPTY_RESPONSE_GATED:
                warnings.append("EMPTY_IMAGE_RESPONSE_RETRY_GATE_VERIFY_AUTH")
            if eid in SUPERSESSION_GATED:
                warnings.append("HELD_ART_SUPERSESSION_REQUIRED")
            ev = rel[eid]
            expected_src = ev["source"]["detailSha256"]
            got_src = c.get("sourceDetailSha256", "")
            if got_src and got_src != expected_src:
                errors.append(f"SOURCE_SHA_MISMATCH:{got_src[:12]}!={expected_src[:12]}")
            elif not got_src:
                warnings.append("MISSING_SOURCE_DETAIL_SHA256")
            if ev.get("artwork") or ev.get("panels"):
                warnings.append(f"EXISTING_LEGACY_ART_OR_PANELS:art={len(ev.get('artwork',[]))},panels={len(ev.get('panels',[]))}")

        raw_img = c.get("imagePath") or c.get("path") or ""
        img_path = (args.base_dir / raw_img) if raw_img else None
        actual_sha, dims, ratio = None, None, None
        if not img_path or not img_path.exists():
            errors.append(f"IMAGE_MISSING:{raw_img}")
        else:
            actual_sha = sha256_file(img_path)
            claimed_sha = c.get("imageSha256") or c.get("sha256")
            if claimed_sha and claimed_sha != actual_sha:
                errors.append(f"IMAGE_SHA_MISMATCH:{claimed_sha[:12]}!={actual_sha[:12]}")
            elif not claimed_sha:
                warnings.append("MISSING_CLAIMED_IMAGE_SHA256")
            with Image.open(img_path) as im:
                dims = list(im.size)
            ratio = round(dims[0] / dims[1], 3) if dims[1] else 0
            if not (1.55 <= ratio <= 1.95):
                warnings.append(f"ASPECT_RATIO_OUT_OF_RANGE:{ratio}")

        status = "PASS_ELIGIBLE" if not errors else "REJECT"
        if errors:
            fail_count += 1
        results.append({
            "eventId": eid,
            "status": status,
            "imageSha256": actual_sha,
            "dimensions": dims,
            "aspectRatio": ratio,
            "errors": errors,
            "warnings": warnings,
        })

    print(json.dumps({
        "manifest": str(args.manifest),
        "totalCandidates": len(candidates),
        "eligible": len(candidates) - fail_count,
        "rejected": fail_count,
        "results": results,
        "rights": "UNVERIFIED",
        "approval": "NONE",
    }, indent=2))
    return 0 if fail_count == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
