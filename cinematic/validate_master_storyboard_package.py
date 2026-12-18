#!/usr/bin/env python3
"""Validate the complete Loreverse storyboard package against canonical sources.

This validator verifies record coverage, source hashes, image links, cue sheets,
story paths, screen appendix, and the actual HTML/PDF evidence. Passing this
structural validator does not grant image rights, source-fidelity approval, or
founder acceptance.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/preproduction"

SOURCES = {
    "sourceAtlas": "data/source_atlas.json",
    "sceneContracts": "data/R15_scene_contracts.json",
    "cinematicIndex": "docs/preproduction/CINEMATIC_INDEX.json",
    "cinematicStoryboard": "docs/preproduction/CINEMATIC_STORYBOARD.json",
    "cinematicDirector": "docs/preproduction/CINEMATIC_DIRECTOR.json",
    "neutralSlates": "docs/preproduction/NEUTRAL_SLATES.json",
    "artQueue": "docs/preproduction/CINEMATIC_ART_QUEUE.json",
    "screenManifest": "docs/preproduction/SCREEN_MANIFEST.json",
    "screenStudies": "docs/preproduction/SCREEN_STUDIES.json",
    "transitions": "docs/preproduction/TRANSITIONS.json",
}

ARTIFACTS = {
    "masterStoryboardJson": "docs/preproduction/MASTER_STORYBOARD.json",
    "masterStoryboardMarkdown": "docs/preproduction/MASTER_STORYBOARD.md",
    "masterStoryboardHtml": "docs/preproduction/MASTER_STORYBOARD.html",
    "masterStoryboardPdf": "docs/preproduction/MASTER_STORYBOARD.pdf",
    "imageManifest": "docs/preproduction/IMAGE_MANIFEST.csv",
    "cameraCues": "docs/preproduction/CAMERA_CUES.json",
    "soundCues": "docs/preproduction/SOUND_CUES.json",
    "storyGraph": "docs/preproduction/STORY_GRAPH.json",
    "htmlBrowserEvidence": "docs/preproduction/MASTER_STORYBOARD_HTML_QA.json",
    "pdfBuildEvidence": "docs/preproduction/MASTER_STORYBOARD_PDF_QA.json",
}


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def read_json(relative: str):
    return json.loads((ROOT / relative).read_text())


def git_value(*args: str) -> str | None:
    try:
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def validate():
    errors: list[str] = []
    checks: dict[str, dict] = {}
    loaded = {name: read_json(path) for name, path in SOURCES.items()}
    master = read_json(ARTIFACTS["masterStoryboardJson"])
    camera = read_json(ARTIFACTS["cameraCues"])
    sound = read_json(ARTIFACTS["soundCues"])
    graph = read_json(ARTIFACTS["storyGraph"])
    atlas_events = loaded["sourceAtlas"]["events"]
    contracts = loaded["sceneContracts"]
    index_events = loaded["cinematicIndex"]["events"]
    master_events = {row["eventId"]: row for row in master["events"]}
    camera_events = {row["eventId"]: row for row in camera["events"]}
    sound_events = sound["events"]

    def record(name, ok, evidence, issue=None):
        checks[name] = {"status": "PASS" if ok else "FAIL", "evidence": evidence}
        if not ok:
            errors.append(issue or name)

    canonical_ids = set(atlas_events)
    record("canonical_event_count", len(canonical_ids) == 2139,
           {"sourceAtlasEvents": len(canonical_ids), "expected": 2139})
    record("contracts_cover_all_events", set(contracts) == canonical_ids,
           {"contractRecords": len(contracts), "missing": sorted(canonical_ids - set(contracts))[:20],
            "extra": sorted(set(contracts) - canonical_ids)[:20]})
    record("cinematic_index_covers_all_events", set(index_events) == canonical_ids,
           {"indexedEvents": len(index_events), "missing": sorted(canonical_ids - set(index_events))[:20],
            "extra": sorted(set(index_events) - canonical_ids)[:20]})
    record("master_json_covers_all_events", set(master_events) == canonical_ids,
           {"masterEvents": len(master_events), "missing": sorted(canonical_ids - set(master_events))[:20],
            "extra": sorted(set(master_events) - canonical_ids)[:20]})

    field_errors = defaultdict(list)
    image_candidate_events = 0
    effective_image_candidate_events = 0
    slate_policy_candidate_events = 0
    effective_image_panel_associations = 0
    slate_policy_panel_associations = 0
    neutral_treatment_events = 0
    missing_scene_images = 0
    approved_images = 0
    approved_panels = 0
    path_membership = defaultdict(list)
    story_paths = {p["pathId"]: p for p in master["paths"]}
    for path_id, path in story_paths.items():
        for eid in path.get("recapEventIds", []) + path.get("observationEventIds", []):
            path_membership[eid].append(path_id)

    for eid in sorted(canonical_ids):
        src = contracts[eid]["source"]
        master_row = master_events.get(eid)
        if master_row is None:
            continue
        event = atlas_events[eid]
        if master_row.get("source", {}).get("sourceEventText") != src.get("source_detail"):
            field_errors["sourceEventText"].append(eid)
        if master_row.get("source", {}).get("sourcePage") != src.get("source_page"):
            field_errors["sourcePage"].append(eid)
        if master_row.get("source", {}).get("sourceUrl") != src.get("plot_source"):
            field_errors["sourceUrl"].append(eid)
        if master_row.get("source", {}).get("sourceUnit") != src.get("unit"):
            field_errors["sourceUnit"].append(eid)
        if not master_row.get("pathIds"):
            field_errors["pathMembership"].append(eid)
        if not isinstance(master_row.get("narrativeContext"), dict):
            field_errors["narrativeContext"].append(eid)
        if not isinstance(master_row.get("direction"), dict):
            field_errors["direction"].append(eid)
        if not isinstance(master_row.get("continuity"), dict):
            field_errors["continuity"].append(eid)
        readiness = master_row.get("readiness", {})
        if readiness.get("imageApproval") != "NOT_APPROVED":
            field_errors["truthfulImageApproval"] .append(eid)
        if readiness.get("release") != "NOT_READY":
            field_errors["truthfulReleaseStatus"].append(eid)
        if readiness.get("imageApproval") == "APPROVED":
            approved_images += 1
        assets = master_row.get("assets", {})
        candidates = assets.get("imageCandidates", [])
        slate_policy = str(src.get("visible_set_policy") or "").strip().lower().startswith(
            "neutral production slate only")
        if candidates:
            image_candidate_events += 1
            if slate_policy:
                slate_policy_candidate_events += 1
            else:
                effective_image_candidate_events += 1
        neutral = assets.get("neutralVisualTreatment")
        if slate_policy and not neutral:
            field_errors["neutralPolicyMissingSlate"].append(eid)
        if slate_policy and master_row.get("direction", {}).get("cameraMovement") != (
                "Static slate; no scene camera path, pan, zoom, or parallax."):
            field_errors["neutralPolicyCameraNotStatic"].append(eid)
        if neutral:
            neutral_treatment_events += 1
            if neutral.get("countsAsEventArtwork") is not False:
                field_errors["neutralSlateNotArtwork"].append(eid)
            if neutral.get("approval") != "NOT_APPROVED":
                field_errors["neutralSlateApproval"].append(eid)
        if not candidates or slate_policy:
            missing_scene_images += 1
        panels = assets.get("storyboardPanels", [])
        image_panel_count = sum(bool(panel.get("image")) for panel in panels)
        if slate_policy:
            slate_policy_panel_associations += image_panel_count
        else:
            effective_image_panel_associations += image_panel_count
        if len(panels) != 3:
            field_errors["threePanelSlots"].append(eid)
        if any(p.get("status") == "APPROVED" for p in panels):
            approved_panels += 1

    for key, bad in field_errors.items():
        record("event_field_" + key, not bad, {"affectedCount": len(bad), "sample": bad[:12]})
    record("event_scene_contract_fields", not field_errors,
           {"fieldErrorCounts": {k: len(v) for k, v in field_errors.items()}})
    slate_only_ids = {
        eid for eid, contract in contracts.items()
        if str(contract.get("source", {}).get("visible_set_policy") or "").strip().lower().startswith(
            "neutral production slate only")
    }
    slate_manifest_ids = {row.get("eventId") for row in loaded["neutralSlates"].get("slates", [])}
    record("all_r15_slate_only_events_have_neutral_slate",
           slate_only_ids <= slate_manifest_ids,
           {"sourcePolicyEvents": len(slate_only_ids),
            "slatesPresent": len(slate_only_ids & slate_manifest_ids),
            "missing": sorted(slate_only_ids - slate_manifest_ids)[:20]})

    camera_ids = set(camera_events)
    camera_errors = []
    for eid, cue in camera_events.items():
        if not isinstance(cue.get("openingFrame"), str) or not cue["openingFrame"].strip():
            camera_errors.append(eid + ":opening")
        if not isinstance(cue.get("primarySubjectOrFocus"), str):
            camera_errors.append(eid + ":focus")
        if not isinstance(cue.get("imageSpaceMovement"), str) or not cue["imageSpaceMovement"].strip():
            camera_errors.append(eid + ":movement")
        if not isinstance(cue.get("endingComposition"), str) or not cue["endingComposition"].strip():
            camera_errors.append(eid + ":ending")
        if not cue.get("transitionOut"):
            camera_errors.append(eid + ":transition")
        if cue.get("durationSeconds") is None:
            camera_errors.append(eid + ":duration")
        contract_detail = contracts.get(eid, {}).get("source", {}).get("source_detail", "")
        if cue.get("sourceDetailSha256") != sha_bytes(contract_detail.encode()):
            camera_errors.append(eid + ":source-hash")
    record("camera_cues_cover_all_events", camera_ids == canonical_ids,
           {"cameraEntries": len(camera_ids), "missing": sorted(canonical_ids - camera_ids)[:15],
            "extra": sorted(camera_ids - canonical_ids)[:15]})
    record("camera_cues_have_required_fields", not camera_errors,
           {"invalidFields": len(camera_errors), "sample": camera_errors[:20]})

    camera_proposal_errors = []
    image_camera_proposals = 0
    for eid, event in master_events.items():
        candidates = event.get("assets", {}).get("imageCandidates", [])
        cue = camera_events.get(eid, {})
        proposal = cue.get("imageCameraProposal")
        source_policy = contracts.get(eid, {}).get("source", {}).get("visible_set_policy", "")
        slate_only = (source_policy.strip().lower().startswith("neutral production slate only") or
                      bool(event.get("assets", {}).get("neutralVisualTreatment")))
        if slate_only:
            if proposal:
                camera_proposal_errors.append(eid + ":proposal-on-neutral-slate")
            if cue.get("movementType") != "STATIC_SLATE":
                camera_proposal_errors.append(eid + ":neutral-slate-movement")
            continue
        if candidates:
            panel = next((p for p in event.get("assets", {}).get("storyboardPanels", [])
                          if p.get("image") and p.get("imageSha256")), None)
            if not proposal:
                camera_proposal_errors.append(eid + ":missing-proposal")
            elif (panel is None or proposal.get("image") != panel.get("image") or
                  proposal.get("imageSha256") != panel.get("imageSha256")):
                camera_proposal_errors.append(eid + ":panel-mismatch")
            elif cue.get("movementType") != "2D_IMAGE_CROP_PROPOSAL":
                camera_proposal_errors.append(eid + ":movement-type")
            elif proposal.get("status") != "PROPOSED_REVIEW_REQUIRED":
                camera_proposal_errors.append(eid + ":proposal-status")
            elif event.get("readiness", {}).get("imageApproval") != "NOT_APPROVED":
                camera_proposal_errors.append(eid + ":approval-state")
            else:
                image_camera_proposals += 1
        elif proposal:
            camera_proposal_errors.append(eid + ":proposal-without-image")
    record("camera_image_proposals_match_held_panels", not camera_proposal_errors,
           {"proposals": image_camera_proposals, "expectedImageEvents": image_candidate_events,
            "errors": len(camera_proposal_errors), "sample": camera_proposal_errors[:20]})

    sound_errors = []
    for eid, cue in sound_events.items():
        for key in ("ambience", "sfx", "narration", "music", "timing", "transition", "reuse"):
            if not cue.get(key):
                sound_errors.append(eid + ":" + key)
        if cue.get("source", {}).get("detailSha256") != sha_bytes(
                contracts.get(eid, {}).get("source", {}).get("source_detail", "").encode()):
            sound_errors.append(eid + ":source-hash")
    record("sound_cues_cover_all_events", set(sound_events) == canonical_ids,
           {"soundEntries": len(sound_events), "missing": sorted(canonical_ids - set(sound_events))[:15],
            "extra": sorted(set(sound_events) - canonical_ids)[:15]})
    record("sound_cues_have_required_fields", not sound_errors,
           {"invalidFields": len(sound_errors), "sample": sound_errors[:20]})

    graph_paths = {p["pathId"]: p for p in graph["paths"]}
    graph_errors = []
    graph_members = set()
    for pid, path in graph_paths.items():
        recap = path.get("recapEventIds", [])
        observations = path.get("observationEventIds", [])
        for eid in recap + observations:
            graph_members.add(eid)
            if eid not in canonical_ids:
                graph_errors.append(pid + ":unknown:" + eid)
        if recap and path.get("openingEvent") != recap[0]:
            graph_errors.append(pid + ":opening")
        if recap and path.get("closingEvent") != recap[-1]:
            graph_errors.append(pid + ":closing")
        if set(recap) & set(observations):
            graph_errors.append(pid + ":timeline-merge")
    record("story_graph_path_coverage", set(graph_paths) == set(master["paths"] and [p["pathId"] for p in master["paths"]]),
           {"paths": len(graph_paths), "expected": len(master["paths"])})
    record("story_graph_event_coverage", graph_members == canonical_ids,
           {"uniqueGraphEvents": len(graph_members), "missing": sorted(canonical_ids - graph_members)[:15]})
    record("story_graph_timeline_integrity", not graph_errors,
           {"errors": len(graph_errors), "sample": graph_errors[:20]})

    expected_sequences = defaultdict(list)
    for path in master["paths"]:
        for rail, field in (("recap", "recapEventIds"),
                            ("observations", "observationEventIds")):
            event_ids = path.get(field, [])
            for position, eid in enumerate(event_ids):
                expected_sequences[eid].append({
                    "pathId": path["pathId"],
                    "rail": rail,
                    "position": position,
                    "previousEventId": event_ids[position - 1] if position else None,
                    "nextEventId": event_ids[position + 1] if position + 1 < len(event_ids) else None,
                })
    sequence_errors = []
    for eid in canonical_ids:
        actual = master_events[eid].get("continuity", {}).get("pathSequences")
        expected = expected_sequences.get(eid, [])
        if actual != expected:
            sequence_errors.append(eid)
    record("event_path_sequences_match_declared_rails", not sequence_errors,
           {"checkedEvents": len(canonical_ids), "mismatches": len(sequence_errors),
            "sample": sequence_errors[:20]})

    manifest_rows = list(csv.DictReader((ROOT / ARTIFACTS["imageManifest"]).open(newline="", encoding="utf-8")))
    rows_by_event = defaultdict(list)
    manifest_errors = []
    image_hash_checks = 0
    slate_hash_checks = 0
    candidate_rows = 0
    excluded_rows = 0
    slate_rows = 0
    missing_rows = 0
    fidelity_exclusions = {row.get("image"): row for row in read_json("cinematic/fidelity_exclusions.json")}
    for row in manifest_rows:
        eid = row.get("eventId", "")
        rows_by_event[eid].append(row)
        if eid not in canonical_ids:
            manifest_errors.append("unknown-event:" + eid)
            continue
        asset_type = row.get("assetType")
        if asset_type == "IMAGE_CANDIDATE":
            candidate_rows += 1
            source_policy = str(contracts.get(eid, {}).get("source", {}).get("visible_set_policy") or "").strip().lower()
            policy_allows_scene_art = not source_policy.startswith("neutral production slate only")
            expected_flag = "true" if policy_allows_scene_art else "false"
            if (row.get("countsAsImage") != expected_flag or
                    row.get("countsAsEventCoverage") != expected_flag):
                manifest_errors.append("candidate-policy-coverage-flag:" + eid)
            p = (ROOT / row.get("assetPath", "")).resolve()
            if not p.is_relative_to(ROOT) or not p.is_file():
                manifest_errors.append("missing-image:" + eid)
            else:
                image_hash_checks += 1
                if sha_file(p) != row.get("assetSha256"):
                    manifest_errors.append("image-hash:" + eid)
            if row.get("approvalStatus") != "NOT_APPROVED":
                manifest_errors.append("image-approved-without-evidence:" + eid)
        elif asset_type == "EXCLUDED_FIDELITY":
            excluded_rows += 1
            p = (ROOT / row.get("assetPath", "")).resolve()
            exclusion = fidelity_exclusions.get(row.get("assetPath"))
            if not p.is_relative_to(ROOT) or not p.is_file():
                manifest_errors.append("missing-excluded-image:" + eid)
            else:
                image_hash_checks += 1
                if sha_file(p) != row.get("assetSha256"):
                    manifest_errors.append("excluded-image-hash:" + eid)
            if (not exclusion or exclusion.get("eventId") != eid or
                    exclusion.get("sha256") != row.get("assetSha256")):
                manifest_errors.append("excluded-image-record-mismatch:" + eid)
            if row.get("approvalStatus") != "NOT_APPROVED":
                manifest_errors.append("excluded-image-approved:" + eid)
            if row.get("countsAsImage") != "false" or row.get("countsAsEventCoverage") != "false":
                manifest_errors.append("excluded-image-counted-as-coverage:" + eid)
        elif asset_type == "NEUTRAL_SLATE":
            slate_rows += 1
            p = (ROOT / row.get("assetPath", "")).resolve()
            if not p.is_relative_to(ROOT) or not p.is_file():
                manifest_errors.append("missing-slate:" + eid)
            else:
                slate_hash_checks += 1
                if sha_file(p) != row.get("assetSha256"):
                    manifest_errors.append("slate-hash:" + eid)
            if row.get("countsAsImage") == "true" or row.get("countsAsEventCoverage") == "true":
                manifest_errors.append("slate-counted-as-art:" + eid)
        elif asset_type == "MISSING_IMAGE":
            missing_rows += 1
            if row.get("missingAsset") != "true":
                manifest_errors.append("missing-row-not-marked:" + eid)
    record("image_manifest_all_events", set(rows_by_event) == canonical_ids,
           {"rows": len(manifest_rows), "uniqueEvents": len(rows_by_event), "missing": sorted(canonical_ids - set(rows_by_event))[:15]})
    record("image_manifest_assets_and_hashes", not manifest_errors,
           {"candidateRows": candidate_rows, "excludedFidelityRows": excluded_rows,
            "neutralSlateRows": slate_rows,
            "missingImageRows": missing_rows, "imageHashesChecked": image_hash_checks,
            "slateHashesChecked": slate_hash_checks, "errors": len(manifest_errors),
            "sample": manifest_errors[:20]})
    master_candidate_pairs = {
        (eid, candidate.get("path"), candidate.get("sha256"))
        for eid, event in master_events.items()
        for candidate in event.get("assets", {}).get("imageCandidates", [])
    }
    manifest_candidate_pairs = {
        (row.get("eventId"), row.get("assetPath"), row.get("assetSha256"))
        for row in manifest_rows if row.get("assetType") == "IMAGE_CANDIDATE"
    }
    missing_candidate_rows = master_candidate_pairs - manifest_candidate_pairs
    record("image_manifest_covers_master_candidates", not missing_candidate_rows,
           {"masterCandidateLinks": len(master_candidate_pairs),
            "manifestCandidateLinks": len(manifest_candidate_pairs),
            "missingLinks": len(missing_candidate_rows),
            "sample": sorted(missing_candidate_rows)[:15]})
    record("all_event_image_approvals_remain_unapproved", approved_images == 0 and approved_panels == 0,
           {"eventImagesApproved": approved_images, "panelsApproved": approved_panels})

    screen_manifest = loaded["screenManifest"]
    screen_studies = loaded["screenStudies"]
    screens = screen_manifest if isinstance(screen_manifest, list) else screen_manifest.get("screens", [])
    studies = screen_studies.get("screens", [])
    transitions = loaded["transitions"]
    record("screen_appendix_coverage", len(screens) == 36 and len(studies) == 36,
           {"manifestScreens": len(screens), "studyScreens": len(studies)})
    record("transition_appendix_coverage", len(transitions) == 107,
           {"transitions": len(transitions), "uniqueIds": len({t.get('id') for t in transitions})})

    html_path = ROOT / ARTIFACTS["masterStoryboardHtml"]
    html_evidence_path = ROOT / ARTIFACTS["htmlBrowserEvidence"]
    html_ok = html_path.is_file() and html_evidence_path.is_file()
    html_evidence = {}
    if html_evidence_path.is_file():
        html_evidence = json.loads(html_evidence_path.read_text())
        html_ok = html_ok and html_evidence.get("status") == "PASS"
        html_hash = html_evidence.get("htmlSha256") or html_evidence.get("sourceSha256", {}).get(
            "docs/preproduction/MASTER_STORYBOARD.html")
        if html_hash != sha_file(html_path):
            html_ok = False
    record("html_browser_review", html_ok,
           {"htmlExists": html_path.is_file(), "evidenceExists": html_evidence_path.is_file(),
            "evidenceStatus": html_evidence.get("status"), "evidence": html_evidence.get("checks", {})})

    pdf_path = ROOT / ARTIFACTS["masterStoryboardPdf"]
    pdf_evidence_path = ROOT / ARTIFACTS["pdfBuildEvidence"]
    pdf_ok = pdf_path.is_file() and pdf_evidence_path.is_file()
    pdf_evidence = {}
    pdf_pages = 0
    if pdf_evidence_path.is_file():
        pdf_evidence = json.loads(pdf_evidence_path.read_text())
        pdf_ok = pdf_ok and pdf_evidence.get("status") in {"PASS", "PASS_WITH_LIMITATIONS"}
        if pdf_evidence.get("sha256") != sha_file(pdf_path):
            pdf_ok = False
        master_hash = sha_file(ROOT / ARTIFACTS["masterStoryboardJson"])
        snapshot = pdf_evidence.get("sourceSnapshot", {})
        if snapshot.get("masterStoryboardSha256") != master_hash:
            pdf_ok = False
    if pdf_path.is_file():
        try:
            from pypdf import PdfReader
            reader = PdfReader(str(pdf_path), strict=False)
            pdf_pages = len(reader.pages)
            cover_text = reader.pages[0].extract_text() or ""
            tail_text = reader.pages[-1].extract_text() or ""
            sample_text = reader.pages[min(2, pdf_pages - 1)].extract_text() or ""
            textual = "Master Illustrated" in cover_text and "w1-1" in sample_text and "SCREEN 36" in tail_text
            pdf_ok = pdf_ok and pdf_pages == pdf_evidence.get("pageCount") and pdf_pages >= 2381 and textual
        except Exception as exc:  # A PDF parser failure is a validation failure.
            pdf_ok = False
            pdf_evidence["parserError"] = str(exc)
    record("pdf_render_and_content", pdf_ok,
           {"pdfExists": pdf_path.is_file(), "pageCount": pdf_pages,
            "evidenceStatus": pdf_evidence.get("status"),
            "evidence": pdf_evidence, "minimumPages": 2381})

    queue_counts = Counter(j.get("status", "UNSPECIFIED") for j in loaded["artQueue"].get("jobs", []))
    slate_ids = {r["eventId"] for r in loaded["neutralSlates"].get("slates", [])}
    uncovered = {eid for eid, row in index_events.items() if not row.get("art")}
    missing_no_slate = uncovered - slate_ids
    manual_review = 0
    blocked_review = 0
    no_retry = 0
    queue_by_id = {j.get("eventId"): j for j in loaded["artQueue"].get("jobs", [])}
    for eid in missing_no_slate:
        reason = queue_by_id.get(eid, {}).get("blockReason") or ""
        if "SAFETY_REJECTED_NO_RETRY" in reason:
            no_retry += 1
        elif eid in read_json("cinematic/blocked-scenes.json"):
            blocked_review += 1
        else:
            manual_review += 1

    counts = {
        "paths": len(master["paths"]),
        "events": len(master_events),
        "panelSlots": master.get("scope", {}).get("requiredPanelSlots"),
        "eventsWithHeldImageCandidates": image_candidate_events,
        "eventsWithEffectiveSceneImageCandidates": effective_image_candidate_events,
        "eventsWithAuditOnlyCandidatesUnderSlatePolicy": slate_policy_candidate_events,
        "panelAssociationsForEffectiveSceneImages": effective_image_panel_associations,
        "panelAssociationsForAuditOnlySlatePolicyCandidates": slate_policy_panel_associations,
        "imageCandidateRecords": candidate_rows,
        "eventsWithoutIndexedImage": missing_scene_images,
        "neutralSlatesNotCountedAsArt": neutral_treatment_events,
        "eventsWithoutImageOrSlate": len(missing_no_slate),
        "manualEditorialReview": manual_review,
        "generationBlocked": blocked_review,
        "safetyNoRetry": no_retry,
        "eventsWithNeutralTreatmentLink": neutral_treatment_events,
        "approvedImages": approved_images,
        "approvedPanels": approved_panels,
        "cameraCueEntries": len(camera_events),
        "eventsWith2DImageCropProposal": image_camera_proposals,
        "cameraProposedReviewRequired": camera.get("counts", {}).get("proposedReviewRequired"),
        "cameraSourceClarificationRequired": camera.get("counts", {}).get("sourceClarificationRequired"),
        "soundCueEntries": len(sound_events),
        "screens": len(screens),
        "transitions": len(transitions),
        "artQueue": dict(queue_counts),
        "eligibleImageJobs": queue_counts.get("ART_REQUIRED", 0),
        "directionRequiredJobs": queue_counts.get("DIRECTION_REQUIRED", 0),
        "candidateHeldQueueRows": queue_counts.get("CANDIDATE_HELD", 0),
    }

    source_hashes = {name: sha_file(ROOT / path) for name, path in SOURCES.items()}
    artifact_hashes = {}
    for name, path in ARTIFACTS.items():
        p = ROOT / path
        if p.is_file():
            artifact_hashes[name] = {"path": path, "sha256": sha_file(p), "bytes": p.stat().st_size}

    generated = datetime.now().astimezone().isoformat(timespec="seconds")
    report = {
        "schemaVersion": 1,
        "generatedAt": generated,
        "status": "PASS" if not errors else "FAIL",
        "preproductionComplete": False,
        "acceptance": "FOUNDER_REVIEW_REQUIRED",
        "currentCheckpoint": {"branch": git_value("branch", "--show-current"), "commit": git_value("rev-parse", "HEAD")},
        "counts": counts,
        "sourceHashes": source_hashes,
        "artifactHashes": artifact_hashes,
        "checks": checks,
        "errors": errors,
        "openGates": open_gates(counts),
        "limits": [
            "The source pointers are Bible page and plot URL references, not film timecodes.",
            "Three panel records can reuse one image and do not count as independent shots.",
            "This package does not build the final website, WebGL scenes or finished audio.",
        ],
    }
    return report, master, counts, source_hashes, artifact_hashes


def open_gates(counts: dict) -> list[str]:
    return [
        "All existing images are unapproved or held; founder visual acceptance is pending.",
        (f"{counts['eventsWithoutIndexedImage']} events have no permitted indexed scene image; "
         f"{counts['neutralSlatesNotCountedAsArt']} linked neutral slates remain separate from scene art."),
        (f"{counts['eventsWithoutImageOrSlate']} events have neither scene image nor slate "
         f"({counts['manualEditorialReview']} manual clarification, "
         f"{counts['generationBlocked']} blocked, {counts['safetyNoRetry']} safety no-retry)."),
        (f"Image queue: {counts['eligibleImageJobs']} eligible generation jobs and "
         f"{counts['directionRequiredJobs']} direction-required jobs; "
         f"{counts['candidateHeldQueueRows']} queue rows already have held candidates."),
        "Camera direction is proposed/clarification-required; semantic visual locators and production timing are not certified.",
        "Sound cues are specifications/studies only; unapproved audio studies remain outside release.",
        "Rights, likeness clearance, canonical visual fidelity and release readiness remain unresolved.",
    ]


def status_markdown(report: dict) -> str:
    c = report["counts"]
    return f'''# Loreverse pre-production status

**Status: {report['status']} structural validation; founder review and source/rights gates remain open. This is a private illustrated storyboard package, not the final website.**

Checkpoint: `{report['currentCheckpoint']['branch']}` at `{report['currentCheckpoint']['commit']}`. Generated {report['generatedAt']}.

## Coverage

| Measure | Current evidence |
|---|---:|
| Story paths | {c['paths']} |
| Source event contracts | {c['events']} |
| Required storyboard panel slots | {c['panelSlots']} |
| Events with held candidate links, including audit-only | {c['eventsWithHeldImageCandidates']} |
| Events with effective scene image candidates under R15 policy | {c['eventsWithEffectiveSceneImageCandidates']} |
| Events with audit-only candidates under slate-only policy | {c['eventsWithAuditOnlyCandidatesUnderSlatePolicy']} |
| Panel associations for effective scene-image candidates | {c['panelAssociationsForEffectiveSceneImages']} |
| Panel associations for audit-only slate-policy candidates | {c['panelAssociationsForAuditOnlySlatePolicyCandidates']} |
| Image candidate records, including alternatives | {c['imageCandidateRecords']} |
| Events without a permitted indexed scene image | {c['eventsWithoutIndexedImage']} |
| Separate neutral production slates; not scene art | {c['neutralSlatesNotCountedAsArt']} |
| Events with neither scene image nor slate | {c['eventsWithoutImageOrSlate']} |
| Manual editorial/source clarification | {c['manualEditorialReview']} |
| Explicitly blocked | {c['generationBlocked']} |
| Safety no-retry | {c['safetyNoRetry']} |
| Camera cue records | {c['cameraCueEntries']} |
| Events with bounded 2D crop proposals linked to held panel hashes | {c['eventsWith2DImageCropProposal']} |
| Camera proposals requiring review | {c['cameraProposedReviewRequired']} |
| Camera cues requiring source clarification | {c['cameraSourceClarificationRequired']} |
| Sound cue records | {c['soundCueEntries']} |
| Website screen states / transitions | {c['screens']} / {c['transitions']} |
| Approved images / panels | {c['approvedImages']} / {c['approvedPanels']} |

The current image queue has {c['eligibleImageJobs']} generation-ready jobs and {c['directionRequiredJobs']} direction-required jobs. {c['candidateHeldQueueRows']} queue rows are already held candidates; they are not counted as new event coverage. Unresolved source, safety and R15 slate-only restrictions were not bypassed. The 2D crop proposals remain unapproved and apply only to the exact held panel image hashes; they do not imply camera or image acceptance.

## Deliverables

- [Master illustrated storyboard Bible, Markdown](MASTER_STORYBOARD.md) and [machine-readable contracts](MASTER_STORYBOARD.json).
- [Interactive storyboard review viewer](MASTER_STORYBOARD.html) and [illustrated PDF](MASTER_STORYBOARD.pdf).
- [Image-to-event manifest](IMAGE_MANIFEST.csv), [camera cues](CAMERA_CUES.json), [sound cues](SOUND_CUES.json), and [story graph](STORY_GRAPH.json).
- [Master artifact index](MASTER_INDEX.json) and [machine-readable validation](PREPRODUCTION_VALIDATION.json).

## Remaining acceptance work

- Founder review of the complete story, image/status exceptions, camera and sound direction.
- Resolve source fidelity, rights and likeness clearance for all held candidates.
- Review/accept the {c['neutralSlatesNotCountedAsArt']} neutral treatments; editorially resolve {c['manualEditorialReview']} scenes and retain the {c['generationBlocked']} blocked plus {c['safetyNoRetry']} no-retry cases as explicit exceptions unless their source status changes.
- The current art queue has {c['eligibleImageJobs']} eligible image-generation jobs and {c['directionRequiredJobs']} direction-required jobs; held candidates and unresolved source gates are not counted as completed approval.
- Certify camera cues against available images and confirm all transition/continuity choices.
- Confirm the private HTML/PDF review package is usable and accept the final storyboard before post-production assembly.

See [PREPRODUCTION_VALIDATION.json](PREPRODUCTION_VALIDATION.json) for per-check evidence and hashes. Passing structural checks does not mean pre-production is complete.
'''


def write_package_index(report: dict):
    names = {
        "masterStoryboardMarkdown": "docs/preproduction/MASTER_STORYBOARD.md",
        "masterStoryboardJson": "docs/preproduction/MASTER_STORYBOARD.json",
        "masterStoryboardPdf": "docs/preproduction/MASTER_STORYBOARD.pdf",
        "masterStoryboardHtml": "docs/preproduction/MASTER_STORYBOARD.html",
        "imageManifest": "docs/preproduction/IMAGE_MANIFEST.csv",
        "cameraCues": "docs/preproduction/CAMERA_CUES.json",
        "soundCues": "docs/preproduction/SOUND_CUES.json",
        "storyGraph": "docs/preproduction/STORY_GRAPH.json",
        "status": "docs/preproduction/PREPRODUCTION_STATUS.md",
        "validation": "docs/preproduction/PREPRODUCTION_VALIDATION.json",
    }
    entries = {}
    for key, path in names.items():
        p = ROOT / path
        if p.is_file():
            entries[key] = {"path": path, "sha256": sha_file(p), "bytes": p.stat().st_size}
    index = {
        "schemaVersion": 1,
        "title": "LOREVERSE MASTER ILLUSTRATED STORYBOARD BIBLE",
        "status": "PRIVATE_PREPRODUCTION_NOT_APPROVED",
        "authoritativeSceneContracts": "docs/preproduction/MASTER_STORYBOARD.json",
        "counts": report["counts"],
        "sourceHashes": report["sourceHashes"],
        "artifacts": entries,
        "policy": "Source- and rights-held artwork remains unapproved. This index does not claim production completion.",
    }
    (OUT / "MASTER_INDEX.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="Validate without writing status, validation, or index files")
    args = ap.parse_args()
    report, _master, _counts, _source_hashes, _artifact_hashes = validate()
    if not args.check:
        (OUT / "PREPRODUCTION_VALIDATION.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
        (OUT / "PREPRODUCTION_STATUS.md").write_text(status_markdown(report))
        write_package_index(report)
    print(json.dumps({"status": report["status"], "preproductionComplete": False,
                      "counts": report["counts"], "errors": report["errors"]}, indent=2))
    if report["errors"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
