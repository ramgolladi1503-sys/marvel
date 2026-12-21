#!/usr/bin/env python3
"""Validate release identity, provenance and local references without modifying files."""
import argparse
import hashlib
import json
import struct
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads((ROOT / path).read_text())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--index", default="LOREVERSE_RELEASE_01/release-index.json")
    args = parser.parse_args()
    errors = []
    checked = {}
    def require(condition, message):
        if not condition:
            errors.append(message)
    def check_file(name, expected):
        if not isinstance(name, str) or not name:
            errors.append("Missing file path")
            return
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            errors.append("Missing or unsafe file: " + name)
            return
        if name not in checked:
            checked[name] = digest(path)
        require(checked[name] == expected, "Hash mismatch: " + name)

    try:
        from r16_policy import (ART_STATUS, INDIVIDUAL_PREFLIGHT,
                                SOURCE_CLARIFICATION, classification,
                                validate_policy)
        index = read(args.index)
        for name, expected in index.get("sourceHashes", {}).items():
            check_file(name, expected)
        provenance = read("LOREVERSE_RELEASE_01/artwork-provenance.json")
        contracts = read("data/R15_scene_contracts.json")
        atlas = read("data/source_atlas.json")
        seals = read("cinematic/reviewed-art.json")
        blocked = read("cinematic/blocked-scenes.json")
        policy = read("cinematic/art_policy.json")
        exclusions = read("cinematic/fidelity_exclusions.json")
        studies = {s["eventId"]: s for s in read("LOREVERSE_RELEASE_01/new-artwork.json")}
        directions = read("LOREVERSE_RELEASE_01/study-direction.json")
        clarifications = read("LOREVERSE_RELEASE_01/source-clarifications.json")
        holds = {x["eventId"]: x for x in read("LOREVERSE_RELEASE_01/generation-holds.json")}
        r16 = read("data/R16_scene_contracts.json")
        validate_policy(r16, contracts, hashlib.sha256(
            (ROOT / "data/R15_scene_contracts.json").read_bytes()).hexdigest(),
            provider_holds=set(blocked) | set(holds), flag_policy=policy)
        shots = {x["slotId"]: x for x in read("LOREVERSE_RELEASE_01/shot-studies.json")}
        associations = {x["slotId"]: x for x in read("LOREVERSE_RELEASE_01/sealed-panel-associations.json")}
        bottlenecks = {x["eventId"]: x for x in read("LOREVERSE_RELEASE_01/bottleneck-review.json")["records"]}
        require(len(bottlenecks) >= 10, "Expected at least ten bottleneck reviews")
        require(set(directions) == set(studies), "Study direction coverage mismatch")
        rejected = read("LOREVERSE_RELEASE_01/rejected-artwork.json")
        rejected_hashes = {r["sha256"] for r in rejected}
        for r in rejected:
            check_file(r["path"], r["sha256"])
            require(r.get("decision") == "REJECT" and r.get("approval") == "NONE",
                    "Invalid rejected-artwork record: " + r["eventId"])
        forbidden_paths = set(policy["blockedPaths"])
        forbidden_hashes = set(policy["blockedSha256"])
        excluded_pairs = {(x["eventId"], x["image"]) for x in exclusions}
        excluded_hashes = {x["sha256"] for x in exclusions}
        master = {e["eventId"]: e for e in read("docs/preproduction/MASTER_STORYBOARD.json")["events"]}
        cinematic = read("docs/preproduction/CINEMATIC_INDEX.json")["events"]
        require(bool(index.get("schemaVersion")), "Missing schema version")
        require(bool(index.get("sourceRevision")), "Missing source revision")
        events = index["events"]
        composition_manifest = ROOT / "LOREVERSE_RELEASE_01/composition-evidence/manifest.json"
        if composition_manifest.is_file():
            for capture in json.loads(composition_manifest.read_text())["entries"]:
                check_file(capture["file"], capture["sha256"])
                eid = capture["eventId"]
                require(eid in events and any(a["sha256"] == capture["sourceImage"]
                        for a in events.get(eid, {}).get("artwork", [])),
                        "Composition source mismatch: " + eid)
                with (ROOT / capture["file"]).open("rb") as stream:
                    header = stream.read(24)
                require(header[:8] == b"\x89PNG\r\n\x1a\n", "Invalid composition PNG: " + eid)
                if len(header) == 24:
                    width, height = struct.unpack(">II", header[16:24])
                    require(abs(width-capture["clip"]["width"]) <= 1
                            and abs(height-capture["clip"]["height"]) <= 1,
                            "Composition dimensions mismatch: " + eid)
        require(set(events) == set(contracts), "Event ID set differs from R15")
        paths = index["paths"]
        require(len(paths) == 205, "Expected 205 paths")
        require(len(events) == 2139, "Expected 2139 events")
        path_ids = [p["id"] for p in paths]
        require(len(set(path_ids)) == len(path_ids), "Duplicate path IDs")
        for p in paths:
            eid_list = p["eventIds"]
            require(len(set(eid_list)) == len(eid_list), "Duplicate event in " + p["id"])
            require(all(e in events for e in eid_list), "Broken navigation in " + p["id"])
            # Source atlas records recap and observation membership separately.
            unit = atlas.get("units", {}).get(p["id"])
            require(bool(unit), "Unknown atlas path: " + p["id"])
            if unit:
                expected = set(unit.get("story", [])) | set(unit.get("scenes", []))
                require(set(eid_list) == expected, "Atlas membership mismatch: " + p["id"])
            for rail, ids in [("recap", p["recapEventIds"]), ("observation", p["observationEventIds"])]:
                for i, eid in enumerate(ids):
                    rail_ref = next((r for r in events[eid].get("sourceRails", [])
                                     if r["pathId"] == p["id"] and r["rail"] == rail), None)
                    require(rail_ref is not None and rail_ref["position"] == i + 1
                            and rail_ref["length"] == len(ids)
                            and rail_ref["previous"] == (ids[i-1] if i else None)
                            and rail_ref["next"] == (ids[i+1] if i+1 < len(ids) else None),
                            "Source rail mismatch: " + eid)
        for eid, event in events.items():
            require(event.get("id") == eid, "Event identity mismatch: " + eid)
            if eid not in contracts:
                continue
            source = contracts[eid]["source"]
            ref = event["source"]
            detail = source["source_detail"]
            if eid in holds:
                require(event.get("generationHold") == holds[eid] and holds[eid].get("approval") == "NONE",
                        "Missing generation hold: " + eid)
                if eid in studies:
                    require(datetime.fromisoformat(studies[eid]["createdAtUtc"]) <
                            datetime.fromisoformat(holds[eid]["recordedAtUtc"]),
                            "Study generated after hold: " + eid)
            if eid in clarifications:
                note = event.get("supplementaryEvidence", {})
                retained_art = event.get("artwork", [])
                retained_panels = event.get("panels", [])
                held_only = (all(a.get("status") == "HOLD_SOURCE_FIDELITY_REVIEW"
                                 and a.get("reviewMode") == "COMPARISON_ONLY" for a in retained_art)
                             and all(p.get("reviewMode") == "COMPARISON_ONLY"
                                     and any(a.get("path") == p.get("image")
                                             and a.get("sha256") == p.get("sha256")
                                             for a in retained_art)
                                     for p in retained_panels))
                study = studies.get(eid, {})
                active_r16 = (eid in r16.get("events", {})
                              and event.get("visualPolicy", {}).get("version") == "R16"
                              and event.get("supplementaryEvidenceStatus") ==
                                  "R16_PREFLIGHT_REVIEWED; R15_NOTE_PRESERVED_AS_HISTORY"
                              and study.get("visualPolicyVersion") == "R16"
                              and study.get("visualStatus") == ART_STATUS
                              and study.get("visualReview", {}).get("decision") == "ACCEPT_PROVISIONAL_ANCHOR"
                              and study.get("visualReview", {}).get("visuallyInspected") is True
                              and bool(study.get("sourceEvidence"))
                              and any(a.get("path") == study.get("path")
                                      and a.get("sha256") == study.get("sha256")
                                      and a.get("status") == ART_STATUS
                                      and a.get("reviewMode") == "PRODUCTION_ONLY"
                                      for a in retained_art)
                              and bool(retained_panels)
                              and all(p.get("reviewMode") == "PRODUCTION_ONLY"
                                      and p.get("image") == study.get("path")
                                      and p.get("sha256") == study.get("sha256")
                                      for p in retained_panels)
                              and all(a.get("status") == "HOLD_SOURCE_FIDELITY_REVIEW"
                                      and a.get("reviewMode") == "COMPARISON_ONLY"
                                      for a in retained_art
                                      if a.get("path") != study.get("path")))
                require(note == clarifications[eid] and note.get("sourceDetail") == detail
                        and note.get("decision") == "RETAIN_NEUTRAL_SLATE"
                        and note.get("approval") == "NONE" and (held_only or active_r16),
                        "Supplementary evidence authority mismatch: " + eid)
                require(bool(note.get("evidence")) and all(x["url"].startswith("https://") for x in note["evidence"]),
                        "Missing supplementary evidence: " + eid)
                if note.get("textStudy"):
                    study = note["textStudy"]
                    require(study.get("status") == "PROPOSED_SOURCE_TEXT_ONLY"
                            and study.get("approval") == "NONE" and study.get("advance") == "VISITOR_ACTION"
                            and [s.get("phase") for s in study.get("steps", [])] == ["Establish", "Reveal", "Hold"]
                            and all(s.get("text") for s in study["steps"]), "Invalid source text study: " + eid)
            if event.get("status") == "BLOCKED":
                plan = event.get("resolutionPlan", {})
                require(plan.get("sourceBeat") == detail and bool(plan.get("tasks"))
                        and plan.get("approval") == "NONE", "Missing blocker resolution plan: " + eid)
            comparison = event.get("editorialComparison")
            if comparison:
                require(comparison.get("sourceBeat") == detail and comparison.get("approval") == "NONE",
                        "Editorial comparison authority mismatch: " + eid)
                for item in comparison["comparisons"]:
                    require(any(a["path"] == item["image"] and a["sha256"] == item["sha256"]
                                for a in event["artwork"]), "Editorial comparison image mismatch: " + eid)
                    require(bool(item.get("visibleEvidence")) and bool(item.get("unresolved")),
                            "Incomplete editorial comparison: " + eid)
            if eid in studies:
                study = event.get("studyProgression", {})
                require(study.get("imageSha256") == studies[eid]["sha256"], "Study direction image mismatch: " + eid)
                require(study.get("approval") == "NONE" and study.get("soundProposal", {}).get("default") == "SILENT",
                        "Study direction authority mismatch: " + eid)
                steps = study.get("progression", {}).get("steps", [])
                require([s.get("phase") for s in steps] == ["Establish", "Focus", "Reveal", "Hold"]
                        and steps[2].get("sourceBeat") == detail
                        and study.get("progression", {}).get("automaticAdvance") is False,
                        "Study progression mismatch: " + eid)
                original = studies[eid].get("alternateForSha256")
                if original:
                    require(any(a.get("sha256") == original and a.get("reviewMode") != "PRODUCTION_ONLY"
                                for a in event.get("artwork", [])), "Missing original held study: " + eid)
                    require(study.get("alternateForSha256") == original and bool(study.get("alternateReason")),
                            "Missing alternate rationale: " + eid)
                for frame in studies[eid]["frames"]:
                    check_file(frame["path"], frame["sha256"])
            require(ref.get("detail") == detail and ref.get("page") == source["source_page"]
                    and ref.get("url") == source["plot_source"], "Source mismatch: " + eid)
            require(ref.get("detailSha256") == hashlib.sha256(detail.encode()).hexdigest(),
                    "Source detail hash mismatch: " + eid)
            require(bool(event.get("status")), "Missing status: " + eid)
            if eid in bottlenecks:
                review = bottlenecks[eid]
                require(event.get("bottleneckReview") == review and review.get("sourceDetail") == detail
                        and review.get("approval") == "NONE" and bool(review.get("remainingRequirement"))
                        and any(a.get("path") == review.get("image") and a.get("sha256") == review.get("sha256")
                                for a in event.get("artwork", [])), "Invalid bottleneck review: " + eid)
                if review.get("decision") == "RECOMMEND_HELD":
                    require(event.get("status") == "COMPLETE_FOR_REVIEW" and eid in studies
                            and bool(studies[eid].get("sourceEvidence")), "Unsupported review readiness: " + eid)
            require(isinstance(event.get("blockers"), list), "Missing blockers: " + eid)
            require("APPROVED" not in str(event.get("status", "")).upper()
                    or "NOT_APPROVED" in str(event.get("status", "")).upper(),
                    "Unsupported approval: " + eid)
            art = event.get("artwork", [])
            slate_only = source.get("visible_set_policy", "").strip().lower().startswith("neutral production slate only")
            r16_class = classification(eid, r16)
            r16_preflight = r16_class == INDIVIDUAL_PREFLIGHT
            legacy_slate_only = slate_only and not r16_preflight
            if eid in blocked or eid == "w22-8" or legacy_slate_only or r16_class == SOURCE_CLARIFICATION:
                require(not art, "Blocked or slate-only event has artwork: " + eid)
            if r16_preflight:
                codes = {b.get("code") for b in event.get("blockers", [])}
                visual_policy = event.get("visualPolicy", {})
                require(visual_policy.get("version") == "R16"
                        and visual_policy.get("classification") == INDIVIDUAL_PREFLIGHT
                        and visual_policy.get("provisionalArtworkStatus") == ART_STATUS
                        and visual_policy.get("generationAuthorized") is False
                        and visual_policy.get("rights") == "UNVERIFIED"
                        and visual_policy.get("founderApproval") == "NONE"
                        and INDIVIDUAL_PREFLIGHT in codes and "NEUTRAL_SLATE_ONLY" not in codes
                        and event.get("shotBrief", {}).get("generationAllowed") is False
                        and event.get("shotBrief", {}).get("generationAuthorized") is False,
                        "Invalid R16 preflight classification: " + eid)
            elif r16_class == SOURCE_CLARIFICATION:
                require(event.get("visualPolicy", {}).get("classification") == SOURCE_CLARIFICATION
                        and "SOURCE_CLARIFICATION" in {b.get("code") for b in event.get("blockers", [])},
                        "R16 source clarification hold was lost: " + eid)
            treatment = event.get("neutralTreatment")
            if legacy_slate_only and eid not in blocked and eid != "w22-8":
                require(bool(treatment) and treatment.get("status") == "SOURCE_RESTRICTED_TEXT_STUDY"
                        and treatment.get("approval") == "NONE"
                        and treatment.get("policy") == source.get("visible_set_policy")
                        and len(treatment.get("steps", [])) == 3
                        and treatment["steps"][0].get("text") == detail,
                        "Invalid neutral source study: " + eid)
            else:
                require(not treatment, "Unexpected neutral source study: " + eid)
            if art:
                known = {a["image"]: a["sha256"] for a in cinematic.get(eid, {}).get("art", [])}
                study = studies.get(eid)
                for a in art:
                    path = a["path"]
                    check_file(path, a["sha256"])
                    require(a["sha256"] not in rejected_hashes, "Rejected artwork indexed: " + eid)
                    record = provenance.get(a.get("provenanceId"), {})
                    require(record.get("eventId") == eid and record.get("path") == path
                            and record.get("sha256") == a["sha256"] and record.get("approval") == "NONE",
                            "Missing or inconsistent provenance: " + eid)
                    if a.get("contactSheet"):
                        check_file(a["contactSheet"], a.get("sheetSha256"))
                        require(1 <= a.get("sheetCell", 0) <= 12, "Invalid sheet cell: " + eid)
                    require(path not in forbidden_paths and a["sha256"] not in forbidden_hashes
                            and (eid, path) not in excluded_pairs and a["sha256"] not in excluded_hashes,
                            "Excluded artwork: " + eid + " " + path)
                    if a.get("reviewMode") == "PRODUCTION_ONLY":
                        require(bool(study) and study.get("path") == path and study.get("sha256") == a["sha256"]
                                and study.get("sourceDetail") == detail
                                and study.get("sourcePolicy") == source.get("visible_set_policy")
                                and study.get("approval") == "NONE" and study.get("rights") == "UNVERIFIED"
                                and eid not in blocked and eid != "w22-8" and not legacy_slate_only
                                and (not r16_preflight or (study.get("visualPolicyVersion") == "R16"
                                     and study.get("visualStatus") == ART_STATUS
                                     and bool(study.get("interpretiveDetails"))))
                                and bool(study.get("sourceEvidence")) and bool(study.get("visualReview")),
                                "Invalid provisional study: " + eid)
                    else:
                        require(seals.get(path) == a["sha256"] and known.get(path) == a["sha256"],
                                "Artwork lacks matching source seal: " + eid + " " + path)
                    require("APPROVED" not in str(a.get("status", "")).upper(),
                            "Unsupported artwork approval: " + eid)
            permitted_panels = {p["panelId"]: (p.get("image"), p.get("imageSha256"))
                                for p in master.get(eid, {}).get("assets", {}).get("storyboardPanels", [])}
            panel_map = {p["id"]: p for p in event.get("panels", [])}
            require(len(panel_map) == len(event.get("panels", [])), "Duplicate panel IDs: " + eid)
            require(len(event.get("panelSlots", [])) == len(permitted_panels)
                    and {s["id"] for s in event.get("panelSlots", [])} == set(permitted_panels),
                    "Panel slot coverage mismatch: " + eid)
            for slot in event.get("panelSlots", []):
                panel = panel_map.get(slot["id"])
                expected = ("UNBUILT_OR_RESTRICTED" if not panel else
                            "HELD_DISTINCT_SHOT" if panel.get("independentShot") else
                            "HELD_CROP" if panel.get("crop") else "HELD_STILL")
                require(slot.get("status") == expected, "Incorrect panel status: " + slot["id"])
            for panel in event.get("panels", []):
                require(panel.get("sha256") not in rejected_hashes
                        and panel.get("renderedSha256") not in rejected_hashes,
                        "Rejected shot linked: " + eid)
                shot = shots.get(panel.get("id"))
                if shot and (panel.get("independentShot") or panel.get("reusedFromPanel")):
                    if eid in holds:
                        require(datetime.fromisoformat(shot["createdAtUtc"]) <
                                datetime.fromisoformat(holds[eid]["recordedAtUtc"]),
                                "Shot generated after safety hold: " + eid)
                    require(shot["eventId"] == eid and shot["sourceDetail"] == detail
                            and any(a["sha256"] == shot["sourceImageSha256"] for a in event.get("artwork", []))
                            and panel.get("image") == shot["path"] and panel.get("sha256") == shot["sha256"]
                            and panel.get("renderedPanel") == shot["path"]
                            and (panel.get("independentShot") is True or (panel.get("reusedFromPanel") == shot.get("reusedFromPanel") and any(
                                p.get("id") == shot.get("reusedFromPanel") and p.get("sha256") == shot["sha256"]
                                for p in event.get("panels", [])))) and shot["approval"] == "NONE"
                            and shot["rights"] == "UNVERIFIED", "Invalid distinct shot: " + eid)
                    cue = shot.get("shotCue", {})
                    require(panel.get("shotCue") == cue and cue.get("status") == "PROPOSED_REVIEW_REQUIRED"
                            and cue.get("advance") == "VISITOR_ACTION"
                            and all(cue.get(k) for k in ("framing", "transition", "sound", "reducedMotion")),
                            "Missing proposed shot cues: " + eid)
                    music = cue.get("musicProposal", {})
                    require(music.get("default") == "SILENT" and music.get("status") == "UNAPPROVED_STUDY"
                            and index["sourceHashes"].get(music.get("asset")) == music.get("sha256")
                            and bool(music.get("sha256")), "Invalid shot music proposal: " + eid)
                    require(provenance.get(panel.get("provenanceId"), {}).get("sha256") == shot["sha256"],
                            "Missing shot provenance: " + eid)
                elif panel.get("sealedAssociation"):
                    assoc = associations.get(panel.get("id"), {})
                    require(assoc.get("eventId") == eid and assoc.get("sourceDetail") == detail
                            and assoc.get("approval") == "NONE" and assoc.get("image") == panel.get("image")
                            and assoc.get("sha256") == panel.get("sha256")
                            and any(a["sha256"] == panel.get("sha256") and a["path"] == panel.get("image")
                                    for a in art), "Invalid sealed association: " + eid)
                elif panel.get("reviewMode") == "PRODUCTION_ONLY":
                    study = studies.get(eid, {})
                    frame = next((f for f in study.get("frames", []) if f["id"] == panel.get("id")), {})
                    require(panel.get("id") in permitted_panels and panel.get("image") == study.get("path")
                            and panel.get("sha256") == study.get("sha256")
                            and panel.get("renderedPanel") == frame.get("path")
                            and panel.get("renderedSha256") == frame.get("sha256"),
                            "Invalid provisional panel: " + eid)
                else:
                    require(permitted_panels.get(panel.get("id")) == (panel.get("image"), panel.get("sha256")),
                            "Panel not associated with source event: " + eid)
                check_file(panel["image"], panel["sha256"])
                require(panel["image"] not in forbidden_paths and panel["sha256"] not in forbidden_hashes
                        and (eid, panel["image"]) not in excluded_pairs and panel["sha256"] not in excluded_hashes
                        and eid != "w22-8" and eid not in blocked and not legacy_slate_only,
                        "Excluded panel: " + eid)
                rendered = panel.get("renderedPanel")
                rendered_hash = panel.get("renderedSha256")
                if rendered or rendered_hash:
                    require(bool(rendered and rendered_hash), "Incomplete rendered panel: " + eid)
                    if rendered and rendered_hash:
                        check_file(rendered, rendered_hash)
                require(bool(panel.get("id")), "Missing panel ID: " + eid)
            direction = event.get("direction", {})
            camera = direction.get("camera", {})
            proposal = camera.get("proposal")
            if proposal:
                require(any(a["path"] == proposal.get("image") and a["sha256"] == proposal.get("imageSha256")
                            for a in art) and proposal.get("method") in ("2D_STILL_CROP", "2D_IMAGE_CROP_PROPOSAL", "IMAGE_CROP_PROPOSAL")
                        and len(proposal.get("keyframes", [])) >= 2,
                        "Camera proposal lacks held image or keyframes: " + eid)
            require(all(direction.get(k) for k in ("camera", "interaction", "sound", "framing")),
                    "Incomplete direction: " + eid)
            for link in direction.get("interaction", {}).get("links", []):
                target = events.get(link.get("target"))
                require(target is not None and target.get("source", {}).get("unit") == link.get("target_unit"),
                        "Broken scene connection: " + eid + " -> " + str(link.get("target")))
            if not art:
                require(bool(event.get("blockers")), "Unexplained missing art: " + eid)
            if event.get("status") == "COMPLETE_FOR_REVIEW":
                package = event.get("reviewPackage", {})
                require(len(event.get("panels", [])) == 3 and package.get("approval") == "NONE"
                        and package.get("camera") and package.get("interaction")
                        and package.get("sound") and package.get("framing"),
                        "Incomplete review package: " + eid)
                require(any(a.get("sha256") == package.get("imageSha256") for a in art),
                        "Review package image mismatch: " + eid)
                sequence = package.get("progression", {})
                steps = sequence.get("steps", [])
                require(sequence.get("automaticAdvance") is False and len(steps) == 4
                        and [s.get("phase") for s in steps] == ["establish", "focus", "reveal", "exit"]
                        and steps[2].get("sourceBeat") == detail
                        and steps[3].get("sourceNext") == source.get("next"),
                        "Invalid scene progression: " + eid)
            if event.get("contactSheet"):
                sheet = event["contactSheet"]
                require((ROOT / sheet).resolve().is_relative_to(ROOT) and (ROOT / sheet).is_file(),
                        "Missing scene contact sheet: " + eid)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(str(exc))
    print(json.dumps({"status": "FAIL" if errors else "PASS", "filesChecked": len(checked),
                      "errorCount": len(errors), "errors": errors}, indent=2))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
