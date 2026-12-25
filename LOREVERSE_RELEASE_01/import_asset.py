#!/usr/bin/env python3
"""Decoupled visual-asset import & validation check for Loreverse R16/R17.
Dry-run by default: validates candidate image existence, SHA-256, dimensions, aspect ratio,
event eligibility, hold registers, and supersession safety without rewriting the graph or deleting originals.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "LOREVERSE_RELEASE_01"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description="Validate a candidate diorama/panel asset for decoupled import.")
    p.add_argument("--event", required=True, help="Canonical event ID (e.g. w3-s4)")
    p.add_argument("--role", default="establish", choices=["establish", "approach", "hold"])
    p.add_argument("--image", required=True, type=Path, help="Path to candidate image file")
    p.add_argument("--source-sha", default="", help="Optional expected sourceDetailSha256")
    args = p.parse_args()

    errors = []
    warnings = []

    rel = json.loads((OUT / "release-index.json").read_text())["events"]
    if args.event not in rel:
        print(json.dumps({"status": "FAIL", "errors": [f"Unknown canonical eventId: {args.event}"]}, indent=2))
        return 1

    ev = rel[args.event]
    gen_holds = {r["eventId"] for r in json.loads((OUT / "generation-holds.json").read_text())}
    blocked = set(json.loads((ROOT / "cinematic/blocked-scenes.json").read_text()))
    exceptions = {r["eventId"] for r in json.loads((ROOT / "cinematic/source_audit_policy.json").read_text())["eventExceptions"]}

    if args.event in gen_holds:
        errors.append("Event is in generation-holds.json (HOLD)")
    if args.event in blocked:
        errors.append("Event is in cinematic/blocked-scenes.json (BLOCKED)")
    if args.event in exceptions:
        errors.append("Event is in cinematic/source_audit_policy.json eventExceptions")

    if args.source_sha and ev["source"]["detailSha256"] != args.source_sha:
        errors.append(f"sourceDetailSha256 mismatch: expected {ev['source']['detailSha256']}, got {args.source_sha}")

    if not args.image.exists():
        errors.append(f"Image file not found: {args.image}")
        print(json.dumps({"status": "FAIL", "eventId": args.event, "errors": errors}, indent=2))
        return 1

    digest = sha256_file(args.image)
    with Image.open(args.image) as im:
        width, height = im.size
        fmt = im.format
    ratio = width / height if height else 0
    if not (1.55 <= ratio <= 1.95):
        warnings.append(f"Aspect ratio {ratio:.2f} deviates from 16:9 (~1.78)")
    if width < 960:
        warnings.append(f"Width {width}px is below recommended 960px minimum")

    existing_art = ev.get("artwork") or []
    supersession_required = bool(existing_art)
    if supersession_required:
        warnings.append(f"Event already has {len(existing_art)} legacy artwork record(s); explicit supersession record required without deleting originals.")

    result = {
        "status": "PASS_ELIGIBLE_DRY_RUN" if not errors else "FAIL",
        "eventId": args.event,
        "role": args.role,
        "imagePath": str(args.image),
        "imageSha256": digest,
        "format": fmt,
        "dimensions": [width, height],
        "aspectRatio": round(ratio, 3),
        "sourceDetail": ev["source"]["detail"],
        "sourceDetailSha256": ev["source"]["detailSha256"],
        "supersessionRequired": supersession_required,
        "rights": "UNVERIFIED",
        "approval": "NONE",
        "errors": errors,
        "warnings": warnings,
    }
    print(json.dumps(result, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
