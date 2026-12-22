#!/usr/bin/env python3
"""Integrate explicitly reviewed R16 existing artwork. Read a reviewed batch from stdin."""
import copy
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "LOREVERSE_RELEASE_01"


def read(name):
    return json.loads((OUT / (name + ".json")).read_text())


def save(name, value):
    (OUT / (name + ".json")).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def main():
    batch = json.load(sys.stdin)
    number = int(batch["batch"])
    output = f"visual-existing-review-batch-{number}"
    if (OUT / (output + ".json")).exists():
        raise ValueError("Batch already exists")
    index = read("release-index")["events"]
    queue = {x["eventId"]: x for x in read("event-anchor-queue")["events"]}
    art = read("new-artwork")
    provenance = read("artwork-provenance")
    verification = read("visual-coverage-verification")
    decisions = read("event-anchor-decisions")
    direction = read("study-direction")
    reservations = read("panel-reservations")["reservations"]
    policy = json.loads((ROOT / "cinematic/art_policy.json").read_text())
    blocked = set(json.loads((ROOT / "cinematic/blocked-scenes.json").read_text()))
    blocked.update(x["eventId"] for x in read("generation-holds"))
    blocked.update(x["eventId"] for x in json.loads((ROOT / "cinematic/source_audit_policy.json").read_text())["eventExceptions"])
    excluded = {x["sha256"] for x in json.loads((ROOT / "cinematic/fidelity_exclusions.json").read_text())}
    excluded.update(x["sha256"] for x in read("rejected-artwork"))
    excluded.update(policy["blockedSha256"])
    paths_blocked = set(policy["blockedPaths"])
    reviewed = set()
    for file in OUT.glob("visual-existing-review-batch-*.json"):
        doc = json.loads(file.read_text())
        for key in ("heldCandidates", "acceptedAsProvisionalAnchors"):
            for row in doc.get(key, []):
                if isinstance(row, dict) and row.get("eventId"):
                    reviewed.add(row["eventId"])
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    template = next(x for x in art if x["eventId"] == "w51.1-6")
    records = []
    seen = set()
    for item in batch["accepted"]:
        eid = item["eventId"]
        if eid in seen or eid in reviewed or eid in blocked or eid in decisions:
            raise ValueError("Previously decided or blocked: " + eid)
        seen.add(eid)
        event = index[eid]
        if queue[eid]["state"] not in ("INDIVIDUAL_PREFLIGHT_REQUIRED", "PREFLIGHT_REQUIRED"):
            raise ValueError("Ineligible queue state: " + eid)
        if any(x["eventId"] == eid for x in reservations):
            raise ValueError("Existing reservation: " + eid)
        if item.get("visuallyInspected") is not True or not all(item.get(k) for k in ("observation", "limits", "focus", "sourceEvidence")):
            raise ValueError("Explicit visual and source review required: " + eid)
        asset = next(x for x in event["artwork"] if x["path"] == item["path"] and x["sha256"] == item["sha256"])
        digest = hashlib.sha256((ROOT / asset["path"]).read_bytes()).hexdigest()
        if digest != asset["sha256"] or digest in excluded or asset["path"] in paths_blocked:
            raise ValueError("Asset integrity or exclusion: " + eid)
        if any(x["eventId"] == eid for x in art):
            raise ValueError("Existing study: " + eid)
        prov = provenance[asset["provenanceId"]]
        frames = [{"id": z["id"], "path": z["renderedPanel"], "sha256": z["renderedSha256"], "crop": z["crop"]} for z in event["panels"] if z["sha256"] == digest]
        if not frames:
            with Image.open(ROOT / asset["path"]) as image:
                width, height = image.size
            frames = [{"id": eid + "/1", "path": asset["path"], "sha256": digest, "crop": [0, 0, width, height]}]
        observation, limits, evidence = item["observation"], item["limits"], item["sourceEvidence"]
        study = copy.deepcopy(template)
        study.update(eventId=eid, path=asset["path"], sha256=digest,
                     sourceAsset={"path": asset["path"], "sha256": digest, "review": "Existing sealed candidate retained."},
                     originalPrompt=prov["prompt"], sourceNote=prov["sourceNote"],
                     sourceDetail=event["source"]["detail"], sourceDetailSha256=event["source"]["detailSha256"],
                     sourceEvidence=evidence, ingestedAtUtc=now, createdAtUtc=None,
                     activePanelIds=[z["id"] for z in frames], frames=frames, cameraFocus=item["focus"],
                     visualReview={"observation": observation, "limits": limits, "decision": "ACCEPT_PROVISIONAL_ANCHOR",
                                   "visuallyInspected": True, "reviewedAtUtc": now},
                     interpretiveDetails=["Environment and props", "Character appearance and positioning", "Lighting and framing"])
        others = [z for z in event["artwork"] if z["sha256"] != digest]
        if others:
            study.update(useForPanels=True, alternateForSha256=others[0]["sha256"],
                         alternateReason="Selected study represents the source-supported action; other originals remain comparison-only.")
        art.append(study)
        verification["records"].append({
            "eventId": eid, "sourceDetailSha256": event["source"]["detailSha256"], "sourceEvidence": evidence,
            "reviewedAtUtc": now, "reviewer": "Codex local visual inspection", "scope": limits,
            "continuity": "One visual beat; crops are repeated views.", "approval": "NONE", "rights": "UNVERIFIED",
            "panels": [{"panelId": z["id"], "imageSha256": digest, "renderedSha256": z["sha256"],
                        "observation": observation, "decision": "VERIFIED_VISUAL_INTERPRETIVE",
                        "approval": "NONE", "rights": "UNVERIFIED"} for z in frames]})
        decisions[eid] = {"decision": "ANCHOR_VERIFIED_INTERPRETIVE", "panelId": eid + "/1", "reason": observation + " " + limits}
        direction[eid] = {"establish": "Establish the scene.", "focus": item["focus"],
                          "reveal": "Wait for explicit visitor action.", "exit": "Explicit Next or Back.",
                          "ambience": "Silent by default.", "sound": "Silent by default."}
        records.append({**item, "sourceDetailSha256": event["source"]["detailSha256"]})
    for name, value in [("new-artwork", art), ("visual-coverage-verification", verification),
                        ("event-anchor-decisions", decisions), ("study-direction", direction),
                        (output, {"batchId": f"R16-EXISTING-ART-REVIEW-{number}", "reviewedAtUtc": now,
                                  "sourceRevision": revision, "reviewScope": "Local visual inspection of existing candidates.",
                                  "heldCandidates": batch.get("held", []), "acceptedAsProvisionalAnchors": records,
                                  "rights": "UNVERIFIED", "approval": "NONE"})]:
        save(name, value)
    print(f"Integrated {len(records)} explicitly reviewed existing anchors")


if __name__ == "__main__":
    main()
