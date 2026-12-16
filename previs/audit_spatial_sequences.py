"""Validate stored spatial capture custody and recorded WebGL evidence."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "docs/preproduction/spatial-sequence-captures"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit():
    index = json.loads((BASE / "index.json").read_text())
    contracts = json.loads((ROOT / "studies/camera_contracts.json").read_text())
    if index["status"] != "HOLD" or index["approved"] != 0:
        raise ValueError("Unexpected approval state")
    count = 0
    for item in index["studies"]:
        manifest_path = (ROOT / item["manifest"]).resolve()
        if not manifest_path.is_relative_to(BASE) or digest(manifest_path) != item["sha256"]:
            raise ValueError("Manifest path or hash mismatch")
        manifest = json.loads(manifest_path.read_text())
        study = item["study"]
        if manifest["study"] != study or manifest["eventId"] != item["eventId"]:
            raise ValueError("Study identity mismatch")
        folder = ROOT / "studies" / study
        for field, path in (
            ("sourceSha256", folder / "source.json"),
            ("glbSha256", folder / "webgl.glb"),
            ("viewerSha256", folder / "view.js"),
            ("cameraContractSha256", ROOT / "studies/camera_contracts.json"),
        ):
            if digest(path) != manifest[field]:
                raise ValueError(f"{study}: stale {field}")
        if manifest["approval"] != "NONE" or len(manifest["frames"]) != 3:
            raise ValueError("Unexpected approval or frame count")
        poses = set()
        for frame, key in zip(manifest["frames"], contracts[study]["keys"]):
            path = (manifest_path.parent / frame["file"]).resolve()
            if not path.is_relative_to(manifest_path.parent) or digest(path) != frame["sha256"]:
                raise ValueError("Frame path or hash mismatch")
            if path.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n" or frame["time"] != key["time"]:
                raise ValueError("Invalid PNG or camera time")
            evidence = frame["evidence"]
            if evidence["glError"] or min(evidence["drawCalls"], evidence["triangles"], evidence["visiblePixels"]) <= 0:
                raise ValueError("Invalid recorded WebGL evidence")
            poses.add(json.dumps(frame["pose"], sort_keys=True))
            count += 1
        if len(poses) != 3:
            raise ValueError("Camera poses are repeated")
    return {"status": "PASS", "studies": len(index["studies"]), "frames": count, "approved": 0}


if __name__ == "__main__":
    print(json.dumps(audit()))
