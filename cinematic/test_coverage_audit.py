"""Tests use tiny isolated manifests and never modify project assets."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from coverage_audit import audit


class CoverageAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.base = self.root / "docs/preproduction"
        self.base.mkdir(parents=True)
        (self.root / "data").mkdir()
        (self.root / "data/R15_scene_contracts.json").write_text(
            json.dumps({"a": {}, "b": {}}))
        (self.base / "CINEMATIC_INDEX.json").write_text(
            json.dumps({"events": {"a": {}, "b": {}}}))
        (self.base / "CINEMATIC_COVERAGE.json").write_text(
            json.dumps({"requiredPanelSlots": 6, "approvedPanels": 0}))
        (self.root / "image.png").write_bytes(b"image")
        self.art = {"version": 1, "images": [
            {"file": "image.png", "eventId": "a",
             "status": "HOLD_SOURCE_FIDELITY_REVIEW",
             "sha256": hashlib.sha256(b"image").hexdigest(),
             "slots": ["a/1", "a/2", "a/3", "invalid"]}]}
        self.save()

    def save(self):
        (self.base / "CINEMATIC_ART_MAP.json").write_text(json.dumps(self.art))

    def test_counts_do_not_promote(self):
        result = audit(self.root, True)
        self.assertEqual(result["sourceEventsWithoutImageCandidate"], 1)
        self.assertEqual(result["sourceEventsOnFidelityHold"], 1)
        self.assertEqual(result["proposedSlotAssociations"], 3)
        self.assertEqual(result["reportedApprovedPanels"], 0)
        self.assertEqual(result["hashMismatches"], [])

    def test_missing_changed_unsafe_and_unknown(self):
        self.art["images"].extend([
            {"file": "missing.png", "eventId": "other", "status": "PENDING_REVIEW"},
            {"file": "../outside.png", "status": "PENDING_REVIEW"},
            {"file": "image.png", "status": "PENDING_REVIEW", "sha256": "wrong"}])
        self.save()
        result = audit(self.root, True)
        self.assertEqual(result["missingFiles"], ["missing.png"])
        self.assertEqual(result["unsafePaths"], ["../outside.png"])
        self.assertEqual(result["hashMismatches"], ["image.png"])
        self.assertEqual(result["unknownSourceIds"], ["other"])
        self.assertEqual(result["duplicateImagePaths"], ["image.png"])

    def test_excluded_fidelity_does_not_count_as_candidate(self):
        self.art["images"][0]["status"] = "EXCLUDED_FIDELITY"
        self.save()
        result = audit(self.root, True)
        self.assertEqual(result["sourceEventsWithImageCandidate"], 0)
        self.assertEqual(result["proposedSlotAssociations"], 0)
        self.assertEqual(result["hashMismatches"], [])

    def test_hash_check_is_explicit(self):
        (self.root / "image.png").write_bytes(b"changed")
        self.assertEqual(audit(self.root)["hashMismatches"], [])
        self.assertEqual(audit(self.root, True)["hashMismatches"], ["image.png"])

    def test_cross_event_image_reuse_is_reported(self):
        duplicate = dict(self.art["images"][0], file="other.png", eventId="b")
        (self.root / "other.png").write_bytes(b"image")
        self.art["images"].append(duplicate)
        self.save()
        digest = duplicate["sha256"]
        self.assertEqual(audit(self.root, True)["crossEventImageHashes"],
                         {digest: ["a", "b"]})


if __name__ == "__main__":
    unittest.main()
