#!/usr/bin/env python3
"""Align camera cue proposals to the held images in master storyboard panels.

The generated cues are bounded 2D crop proposals only. They do not approve
artwork, certify source fidelity, or imply spatial/parallax camera movement.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CAMERA = ROOT / "docs/preproduction/CAMERA_CUES.json"
DEFAULT_MASTER = ROOT / "docs/preproduction/MASTER_STORYBOARD.json"


def _safe_asset(root: Path, rel_path: str, expected_sha: str) -> Path:
    candidate = (root / rel_path).resolve()
    if not candidate.is_relative_to(root.resolve()) or not candidate.is_file():
        raise ValueError(f"Unsafe or missing storyboard image: {rel_path}")
    digest = hashlib.sha256(candidate.read_bytes()).hexdigest()
    if digest != expected_sha:
        raise ValueError(f"Storyboard image hash mismatch: {rel_path}")
    return candidate


def _frames(director: dict) -> tuple[list[dict], dict]:
    limits = director.get("limits") or {"maxScale": 1.08, "maxOffsetPercent": 5}
    max_scale = limits.get("maxScale", 1.08)
    max_offset = limits.get("maxOffsetPercent", 5)
    raw_frames = director.get("frames")
    if isinstance(raw_frames, list) and raw_frames:
        frames = [{
            "at": frame.get("at"),
            "scale": frame.get("scale"),
            "xPercent": frame.get("xPercent", 0),
            "yPercent": frame.get("yPercent", 0),
        } for frame in raw_frames]
    else:
        times = director.get("normalizedTiming") or [0, 1]
        scales = director.get("scale") or [1, 1]
        if len(times) != len(scales) or not times:
            raise ValueError("Image crop timing and scale arrays must have equal nonzero lengths")
        frames = [{"at": at, "scale": scale, "xPercent": 0, "yPercent": 0}
                  for at, scale in zip(times, scales)]
    if not frames:
        frames = [
            {"at": 0, "scale": 1, "xPercent": 0, "yPercent": 0},
            {"at": 1, "scale": 1, "xPercent": 0, "yPercent": 0},
        ]
    if frames[0]["at"] != 0 or frames[-1]["at"] != 1:
        raise ValueError("Image crop keyframes must begin at 0 and end at 1")
    previous = -1
    for frame in frames:
        at, scale = frame["at"], frame["scale"]
        if not isinstance(at, (int, float)) or not previous < at <= 1:
            raise ValueError("Image crop keyframe times must increase from 0 to 1")
        if not isinstance(scale, (int, float)) or not 1 <= scale <= max_scale:
            raise ValueError(f"Image crop scale {scale!r} exceeds declared bounds")
        for axis in ("xPercent", "yPercent"):
            value = frame[axis]
            if not isinstance(value, (int, float)) or abs(value) > max_offset:
                raise ValueError(f"Image crop {axis} {value!r} exceeds declared bounds")
        previous = at
    return frames, {"maxScale": max_scale, "maxOffsetPercent": max_offset}


def build(camera: dict, master: dict, root: Path = ROOT) -> tuple[dict, int]:
    cues = camera.get("events")
    events = master.get("events")
    if not isinstance(cues, list) or not isinstance(events, list):
        raise ValueError("Camera cues and master storyboard must contain event arrays")
    cue_by_id = {cue.get("eventId"): cue for cue in cues}
    master_by_id = {event.get("eventId"): event for event in events}
    contract_path = root / "data/R15_scene_contracts.json"
    contracts = json.loads(contract_path.read_text(encoding="utf-8")) if contract_path.is_file() else {}
    if None in cue_by_id or len(cue_by_id) != len(cues):
        raise ValueError("Camera cue event IDs must be present and unique")
    if None in master_by_id or len(master_by_id) != len(events):
        raise ValueError("Master storyboard event IDs must be present and unique")
    if set(cue_by_id) != set(master_by_id):
        raise ValueError("Camera cues and master storyboard event IDs differ")

    changed = 0
    for event_id, event in master_by_id.items():
        cue = cue_by_id[event_id]
        assets = event.get("assets", {})
        source_policy = contracts.get(event_id, {}).get("source", {}).get("visible_set_policy", "")
        slate_only = source_policy.strip().lower().startswith("neutral production slate only")
        if assets.get("neutralVisualTreatment") or slate_only:
            # R15 slate-only events may retain historical image candidates for
            # audit, but they must not receive scene crops or camera direction.
            slate_values = {
                "openingFrame": "Static neutral production slate; show only the source event ID and source detail.",
                "primarySubjectOrFocus": "Source event label and detail only.",
                "imageSpaceMovement": "None. Keep the slate static; no location, action staging, camera path, pan, zoom, or parallax.",
                "movementType": "STATIC_SLATE",
                "endingComposition": "Hold the neutral slate unchanged until visitor action.",
            }
            stale = bool(cue.get("imageCameraProposal")) or any(
                cue.get(key) != value for key, value in slate_values.items()
            )
            cue.pop("imageCameraProposal", None)
            cue.update(slate_values)
            if stale:
                changed += 1
            continue
        candidates = assets.get("imageCandidates") or []
        if not candidates:
            if cue.get("imageCameraProposal"):
                raise ValueError(f"Stale image camera proposal for event without artwork: {event_id}")
            continue
        candidate_assets = {(x.get("path"), x.get("sha256")) for x in candidates}
        panel = next((p for p in assets.get("storyboardPanels", [])
                      if p.get("image") and p.get("imageSha256")), None)
        if panel is None or (panel["image"], panel["imageSha256"]) not in candidate_assets:
            raise ValueError(f"No storyboard panel matches an indexed image candidate: {event_id}")
        _safe_asset(root, panel["image"], panel["imageSha256"])
        director = panel.get("directorCue") or {}
        frames, limits = _frames(director)
        focus = director.get("focus") or cue.get("primarySubjectOrFocus") or event_id
        proposal = {
            "status": "PROPOSED_REVIEW_REQUIRED",
            "panelId": panel.get("panelId"),
            "image": panel["image"],
            "imageSha256": panel["imageSha256"],
            "sourcePanelStatus": panel.get("status", "UNSPECIFIED"),
            "method": director.get("method") or director.get("mode") or "2D_IMAGE_CROP_PROPOSAL",
            "focus": focus,
            "durationSeconds": cue.get("durationSeconds"),
            "keyframes": frames,
            "limits": limits,
            "reducedMotion": "Show the complete, uncropped diorama as a still.",
        }
        cue["openingFrame"] = "Begin with the complete diorama and circular platform visible."
        cue["primarySubjectOrFocus"] = focus
        cue["imageSpaceMovement"] = (
            "Apply the bounded normalized 2D crop keyframes in imageCameraProposal. "
            "Do not use spatial orbit, parallax, or inferred depth."
        )
        cue["movementType"] = "2D_IMAGE_CROP_PROPOSAL"
        cue["endingComposition"] = (
            "Hold the final proposed crop; use the complete uncropped diorama when "
            "motion is reduced or the focus is uncertain."
        )
        cue["imageCameraProposal"] = proposal
        changed += 1
    camera.setdefault("counts", {})["eventsWith2DImageCropProposal"] = changed
    return camera, changed


def write_atomic(path: Path, data: dict) -> None:
    payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    fd, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        Path(name).replace(path)
    except BaseException:
        Path(name).unlink(missing_ok=True)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--camera", type=Path, default=DEFAULT_CAMERA)
    parser.add_argument("--master", type=Path, default=DEFAULT_MASTER)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="write aligned proposals")
    mode.add_argument("--check", action="store_true", help="fail if proposals are stale")
    args = parser.parse_args()
    original = json.loads(args.camera.read_text(encoding="utf-8"))
    before = copy.deepcopy(original)
    master = json.loads(args.master.read_text(encoding="utf-8"))
    built, count = build(original, master, ROOT)
    changed = built != before
    if args.write and changed:
        write_atomic(args.camera, built)
    if args.check and changed:
        raise SystemExit("Camera proposals are stale; run with --write after reviewing the storyboard panels")
    print(json.dumps({"imageCropProposals": count, "changed": changed,
                      "status": "PROPOSED_NOT_APPROVED"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
