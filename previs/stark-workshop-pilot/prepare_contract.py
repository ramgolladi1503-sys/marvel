"""Extract only the two gated companion observations from the source contract."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SOURCE = ROOT / "data/R15_scene_contracts.json"
IDS = ("w1-s2", "w1-s3")


def main():
    raw = SOURCE.read_bytes()
    records = json.loads(raw)
    result = {"source": "data/R15_scene_contracts.json",
              "sourceSha256": hashlib.sha256(raw).hexdigest(), "events": {}}
    for event in IDS:
        row = records[event]
        if row["source"]["id"] != event or row["source"]["unit"] != "w1":
            raise ValueError("Unexpected source identity")
        result["events"][event] = {
            "source": row["source"],
            "interaction": row["interaction"],
            "exit": row["source"].get("exit_transition"),
            "productionStatus": row["production_status"],
        }
    target = HERE / "contract.json"
    target.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print("Extracted", len(IDS), "source observations")


if __name__ == "__main__":
    main()
