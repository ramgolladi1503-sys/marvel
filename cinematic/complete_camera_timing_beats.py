#!/usr/bin/env python3
"""Add explicit proposed timing phases to camera cues that lack them.

This fills structural pacing metadata only. It does not author or approve
camera movement, source fidelity, image framing, or production timing.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "docs/preproduction/CAMERA_CUES.json"
PHASES = (
    ("Establish", 0.25),
    ("Approach / focus", 0.40),
    ("Hold for visitor", 0.35),
)
BASIS = "PROPOSED_PHASE_ALLOCATION_FROM_EXISTING_CUE_DURATION"


def allocate(duration: float) -> list[dict]:
    if not isinstance(duration, (int, float)) or isinstance(duration, bool) or duration <= 0:
        raise ValueError(f"Invalid cue duration: {duration!r}")
    # Round internal boundaries to milliseconds and force the last boundary to
    # the authoritative cue duration to avoid accumulated rounding drift.
    boundaries = [0.0]
    for _name, fraction in PHASES[:-1]:
        boundaries.append(round(duration * (sum(x[1] for x in PHASES[:len(boundaries)])), 3))
    boundaries.append(float(duration))
    return [
        {"phase": name, "start": boundaries[i], "end": boundaries[i + 1]}
        for i, (name, _fraction) in enumerate(PHASES)
    ]


def process(data: dict) -> tuple[dict, int]:
    cues = data.get("events")
    if not isinstance(cues, list):
        raise ValueError("CAMERA_CUES.json must contain an events array")
    seen: set[str] = set()
    changed = 0
    for cue in cues:
        event_id = cue.get("eventId")
        if not event_id or event_id in seen:
            raise ValueError(f"Missing or duplicate event ID: {event_id!r}")
        seen.add(event_id)
        if cue.get("timingBeats"):
            continue
        cue["timingBeats"] = allocate(cue.get("durationSeconds"))
        cue["timingBeatsBasis"] = BASIS
        changed += 1
    return data, changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate only; do not write")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    data, changed = process(data)
    invalid = []
    for cue in data["events"]:
        phases = cue.get("timingBeats", [])
        if len(phases) != 3 or phases[0].get("start") != 0:
            invalid.append(cue["eventId"])
            continue
        if any(phases[i].get("end") != phases[i + 1].get("start") for i in range(2)):
            invalid.append(cue["eventId"])
        if phases[-1].get("end") != cue.get("durationSeconds"):
            invalid.append(cue["eventId"])
        if cue.get("timingBeatsBasis") == BASIS and cue.get("status") not in (
                "PROPOSED_REVIEW_REQUIRED", "SOURCE_CLARIFICATION_REQUIRED"):
            invalid.append(cue["eventId"])
    if invalid:
        raise SystemExit("Invalid timing coverage: " + ", ".join(invalid[:20]))
    if not args.check and changed:
        args.input.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"events": len(data["events"]), "newTimingBeats": changed,
                      "status": "PASS_PROPOSED_ONLY"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
