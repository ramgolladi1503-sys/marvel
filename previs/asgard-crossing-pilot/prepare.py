"""Pin the two baked GLBs and extract the permitted source observation."""
from pathlib import Path
import hashlib
import json
import struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / "data/R15_scene_contracts.json"
OUTPUT = ROOT / "spatial/asgard-crossing/output"


def inspect_glb(path):
    raw = path.read_bytes()
    magic, version, size, n, kind = struct.unpack_from("<5I", raw)
    if magic != 0x46546C67 or version != 2 or size != len(raw) or kind != 0x4E4F534A:
        raise ValueError("Invalid GLB")
    data = json.loads(raw[20:20+n])
    for node in data.get("nodes", []):
        if any(k in node for k in ("matrix", "translation", "rotation", "scale", "children")):
            raise ValueError("Expected identity-transformed baked meshes")
    positions = []
    for mesh in data["meshes"]:
        for primitive in mesh["primitives"]:
            if primitive.get("mode", 4) != 4 or "indices" not in primitive:
                raise ValueError("Expected indexed triangles")
            positions.append(data["accessors"][primitive["attributes"]["POSITION"]])
    if not positions:
        raise ValueError("No geometry")
    bounds = [[min(a["min"][i] for a in positions) for i in range(3)],
              [max(a["max"][i] for a in positions) for i in range(3)]]
    return {"file": str(path.relative_to(ROOT)), "sha256": hashlib.sha256(raw).hexdigest(),
            "bounds": bounds, "primitives": len(positions)}


def main():
    assets = {state: inspect_glb(OUTPUT / f"asgard-{state}.glb")
              for state in ("intact", "severed")}
    rail = json.loads((OUTPUT / "camera-rail.json").read_text())
    if rail["sourceEvent"] != "w4-9" or rail["coordinateSystem"] != "Blender Z-up":
        raise ValueError("Unexpected rail")
    raw = SOURCE.read_bytes()
    record = json.loads(raw)["w4-9"]
    if record["source"]["id"] != "w4-9":
        raise ValueError("Unexpected event")
    result = {"status": "PRIVATE_STUDY_REVIEW_REQUIRED", "assets": assets,
              "rail": rail, "sourceSha256": hashlib.sha256(raw).hexdigest(),
              "source": record["source"], "interaction": record["interaction"],
              "coordinates": "glTF Y-up. Rail uses Blender Z-up and is converted at runtime."}
    (HERE / "study.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print("Pinned", ", ".join(assets), "for w4-9")


if __name__ == "__main__":
    main()
