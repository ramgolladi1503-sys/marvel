"""Build and verify the private spatial review manifest. No network access."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "spatial/manifest.json"
SOURCE = "data/R15_scene_contracts.json"


def read(path):
    return json.loads((ROOT / path).read_text())


def digest(path):
    h = hashlib.sha256()
    with (ROOT / path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def file_record(path):
    p = (ROOT / path).resolve()
    if not p.is_relative_to(ROOT) or not p.is_file():
        raise ValueError(f"Missing or unsafe file {path}")
    return {"path": path, "sha256": digest(path), "bytes": p.stat().st_size}


def pinned(path, expected):
    record = file_record(path)
    if record["sha256"] != expected:
        raise ValueError(f"Hash mismatch for {path}")
    return record


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Compare with the committed manifest")
    args = parser.parse_args()
    source = read(SOURCE)
    source_hash = digest(SOURCE)
    studies = []

    def add(key, ids, pilot, contract, assets, rail, editable, limits, validation=None, renders=()):
        data = read(contract)
        if "sourceSha256" in data and data["sourceSha256"] != source_hash:
            raise ValueError(f"Stale source contract {contract}")
        for event in ids:
            if event not in source:
                raise ValueError(f"Unknown source event {event}")
        if "sourceEvent" in data:
            if data["sourceEvent"] != ids[0] or data["source"] != source[ids[0]]["source"]:
                raise ValueError(f"Source mismatch {contract}")
        evidence_path = f"{pilot}/evidence/browser-results.json"
        evidence = read(evidence_path)
        if evidence.get("status") != "PASS" or not all(evidence["checks"].values()):
            raise ValueError(f"Unsuccessful browser evidence {evidence_path}")
        captures = [
            pinned(f"{pilot}/evidence/{name}.png", sha)
            for name, sha in evidence["captures"].items()
        ]
        for a in assets:
            if a["sha256"] not in json.dumps(evidence):
                raise ValueError(f"Asset not represented in browser evidence {a['path']}")
        validated = None
        if validation:
            v = read(validation)
            if v["sourceEvent"] != ids[0]:
                raise ValueError(f"Validation source mismatch {validation}")
            validated = file_record(validation)
        studies.append({
            "id": key,
            "eventIds": ids,
            "sourceLocators": [
                {k: source[e]["source"].get(k) for k in
                 ("id", "unit", "title", "kind", "source_page", "plot_source")}
                for e in ids
            ],
            "status": "PRIVATE_STUDY_REVIEW_REQUIRED",
            "founderApproval": "NONE",
            "viewer": file_record(f"{pilot}/index.html"),
            "contract": file_record(contract),
            "assets": [pinned(a["path"], a["sha256"]) for a in assets],
            "editable": [file_record(p) for p in editable],
            "camera": rail,
            "evidence": {"report": file_record(evidence_path), "status": evidence["status"],
                         "browser": evidence["browser"], "checks": evidence["checks"],
                         "captures": captures},
            "validation": validated,
            "renders": [file_record(p) for p in renders],
            "limitations": limits
        })

    award_report = ROOT / "previs/award-venue-pilot/evidence/browser-results.json"
    if award_report.exists():
        award = read("previs/award-venue-pilot/study.json")
        add("award-venue", ["w1-s1"], "previs/award-venue-pilot",
            "previs/award-venue-pilot/study.json",
            [{"path": award["file"], "sha256": award["sha256"]}],
            {"type": "Blender Z-up rail converted to glTF Y-up", "path": file_record(
                "spatial/award-venue/camera-rail.json"),
             "note": "Interpretive ballroom and award locator. Explicit link to w1-s2 companion study."},
            ["spatial/award-venue/award-venue.blend"],
            ["Interpretive casino ballroom and abstract award. Exact venue, award design and actors remain unverified or unmodeled.",
             "Visual approval and franchise rights remain unverified."],
            validation="spatial/award-venue/validation.json",
            renders=[f"spatial/award-venue/cycles-{n:02d}.png" for n in (1, 86, 132)])

    stark = read("previs/stark-workshop-pilot/asset.json")
    add("stark-workshop", ["w1-s2", "w1-s3"], "previs/stark-workshop-pilot",
        "previs/stark-workshop-pilot/contract.json",
        [{"path": stark["file"], "sha256": stark["sha256"]}],
        {"type": "Executable blocking in viewer", "path": file_record("previs/stark-workshop-pilot/viewer.js"),
         "note": "w1-s2 to w1-s3 explicit cut. Camera and marker are interpretive."},
        ["spatial/stark-workshop/stark-workshop-editable.blend"],
        ["Workshop blocking only. Actor staging and device action remain unapproved.",
         "The next observation is not a completed depiction of the test."],
        renders=[f"spatial/stark-workshop/cycles-frame-{n:02d}.png" for n in (1, 48, 72)])

    asgard = read("previs/asgard-crossing-pilot/study.json")
    add("asgard-crossing", ["w4-9"], "previs/asgard-crossing-pilot",
        "previs/asgard-crossing-pilot/study.json", [{"path": a["file"], "sha256": a["sha256"]} for a in asgard["assets"].values()],
        {"type": "Blender Z-up rail converted to glTF Y-up", "path": file_record(
            "spatial/asgard-crossing/output/camera-rail.json"),
         "note": "Same-pose state reveal. Camera path and geometry remain interpretive."},
        ["spatial/asgard-crossing/output/asgard-crossing.blend"],
        ["Two geometric states only. Narrative staging, scale and art direction need approval.",
         "Camera collision and final production rendering are not certified."],
        renders=[f"spatial/asgard-crossing/output/asgard-{state}.png" for state in ("intact", "severed")])

    ny_report = ROOT / "previs/new-york-2012-pilot/evidence/browser-results.json"
    if ny_report.exists():
        ny = read("previs/new-york-2012-pilot/study.json")
        add("new-york-2012", ["w6-8"], "previs/new-york-2012-pilot",
            "previs/new-york-2012-pilot/study.json",
            [{"path": ny["file"], "sha256": ny["sha256"]}],
            {"type": "Blender Z-up rail converted to glTF Y-up", "path": file_record(
                "spatial/new-york-2012/output/camera-rail.json"),
             "note": "Skyline and tower locator only. Portal and people are unmodeled."},
            ["spatial/new-york-2012/output/new-york-2012.blend"],
            ["Interpretive skyline and tower locator only. Portal and people are unmodeled.",
             "Visual fidelity, continuity and rights remain under review."],
            validation="spatial/new-york-2012/validation.json",
            renders=[f"spatial/new-york-2012/output/frame-{n:03d}.png" for n in (1, 48, 96)])

    wakanda_report = ROOT / "previs/wakanda-exterior-pilot/evidence/browser-results.json"
    if wakanda_report.exists():
        w = read("previs/wakanda-exterior-pilot/study.json")
        add("wakanda-exterior", ["w18-1"], "previs/wakanda-exterior-pilot",
            "previs/wakanda-exterior-pilot/study.json",
            [{"path": w["file"], "sha256": w["sha256"]}],
            {"type": "Blender Z-up rail converted to glTF Y-up", "path": file_record(
                "spatial/wakanda-exterior/camera-rail.json"),
             "note": "Exterior context only. Ceremony and actors are unmodeled."},
            ["spatial/wakanda-exterior/wakanda-exterior.blend"],
            ["Interpretive exterior context only. Ceremony and actors remain unmodeled.",
             "The next event has an explicit unavailable slate. Visual fidelity and rights remain under review."],
            validation="spatial/wakanda-exterior/validation.json",
            renders=[f"spatial/wakanda-exterior/cycles-{n:02d}.png" for n in (1, 36, 72)])

    apartment_report = ROOT / "previs/apartment-breathing-pilot/evidence/browser-results.json"
    if apartment_report.exists():
        apartment = read("previs/apartment-breathing-pilot/study.json")
        add("apartment-breathing", ["w2-s2"], "previs/apartment-breathing-pilot",
            "previs/apartment-breathing-pilot/study.json",
            [{"path": apartment["file"], "sha256": apartment["sha256"]}],
            {"type": "Blender Z-up rail converted to glTF Y-up", "path": file_record(
                "spatial/apartment-breathing/camera-rail.json"),
             "note": "Interior only. The floor locator is an interpretive cue."},
            ["spatial/apartment-breathing/apartment-breathing.blend"],
            ["Interpretive apartment. Exact layout and furnishings remain unverified. The character and breathing action are unmodeled.",
             "The next event has an unavailable slate. Visual fidelity and rights remain under review."],
            validation="spatial/apartment-breathing/validation.json",
            renders=[f"spatial/apartment-breathing/cycles-{n:03d}.png" for n in (1, 71, 108)])

    campus_report = ROOT / "previs/campus-courtyard-pilot/evidence/browser-results.json"
    if campus_report.exists():
        campus = read("previs/campus-courtyard-pilot/study.json")
        add("campus-courtyard", ["w2-s3"], "previs/campus-courtyard-pilot",
            "previs/campus-courtyard-pilot/study.json",
            [{"path": campus["file"], "sha256": campus["sha256"]}],
            {"type": "Blender Z-up rail converted to glTF Y-up", "path": file_record(
                "spatial/campus-courtyard/camera-rail.json"),
             "note": "Interpretive courtyard. The bench is a proposed locator."},
            ["spatial/campus-courtyard/campus-courtyard.blend"],
            ["Interpretive campus courtyard. Exact location, staging and characters remain unverified or unmodeled.",
             "The next event has an unavailable slate. Visual fidelity and rights remain under review."],
            validation="spatial/campus-courtyard/validation.json",
            renders=[f"spatial/campus-courtyard/cycles-{n:03d}.png" for n in (1, 79, 120)])

    cavern_report = ROOT / "previs/storm-cavern-pilot/evidence/browser-results.json"
    if cavern_report.exists():
        cavern = read("previs/storm-cavern-pilot/study.json")
        add("storm-cavern", ["w2-s4"], "previs/storm-cavern-pilot",
            "previs/storm-cavern-pilot/study.json",
            [{"path": cavern["file"], "sha256": cavern["sha256"]}],
            {"type": "Blender Z-up rail converted to glTF Y-up", "path": file_record(
                "spatial/storm-cavern/camera-rail.json"),
             "note": "Interpretive cavern. The dry shelf is a proposed locator."},
            ["spatial/storm-cavern/storm-cavern.blend"],
            ["Interpretive storm shelter. Exact location and staging remain unverified. Characters and sheltering action are unmodeled.",
             "The next event has an unavailable slate. Visual fidelity and rights remain under review."],
            validation="spatial/storm-cavern/validation.json",
            renders=[f"spatial/storm-cavern/cycles-{n:03d}.png" for n in (1, 71, 108)])

    lab_report = ROOT / "previs/lab-interior-pilot/evidence/browser-results.json"
    if lab_report.exists():
        lab = read("previs/lab-interior-pilot/study.json")
        add("lab-interior", ["w2-s5"], "previs/lab-interior-pilot",
            "previs/lab-interior-pilot/study.json",
            [{"path": lab["file"], "sha256": lab["sha256"]}],
            {"type": "Blender Z-up rail converted to glTF Y-up", "path": file_record(
                "spatial/lab-interior/camera-rail.json"),
             "note": "Architectural cutaway only. The bare island is an interpretive locator."},
            ["spatial/lab-interior/lab-interior.blend"],
            ["Architectural interior only. Exact location and staging remain unverified. Characters, samples and discovery are unmodeled.",
             "The next event has an unavailable slate. Visual fidelity and rights remain under review."],
            validation="spatial/lab-interior/validation.json",
            renders=[f"spatial/lab-interior/cycles-{n:03d}.png" for n in (1, 71, 108)])

    diner = read("previs/roadside-diner-pilot/study.json")
    add("roadside-diner", ["w4-s3"], "previs/roadside-diner-pilot",
        "previs/roadside-diner-pilot/study.json",
        [{"path": diner["file"], "sha256": diner["sha256"]}],
        {"type": "Blender Z-up rail converted to glTF Y-up", "path": file_record(
            "spatial/roadside-diner/camera-rail.json"), "note": "Static ceramic locator only."},
        ["spatial/roadside-diner/roadside-diner.blend"],
        ["Interpretive diner with static ceramic fragments. Character and action unmodeled; exact set and rights unverified.",
         "Next w4-s4 unavailable slate."],
        validation="spatial/roadside-diner/validation.json",
        renders=[f"spatial/roadside-diner/cycles-{n:03d}.png" for n in (1, 71, 108)])

    # Additional studies are admitted only when explicitly integrated with a validated report.
    result = {"schemaVersion": 1, "source": pinned(SOURCE, source_hash),
              "scope": "Private spatial pilots only; no production or founder approval implied.",
              "studies": studies}
    encoded = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if OUT.read_text() != encoded:
            raise SystemExit("Manifest differs. Rebuild and review changes.")
    else:
        OUT.write_text(encoded)
    print(f"PASS {len(studies)} studies, source, asset and capture hashes verified")


if __name__ == "__main__":
    main()
