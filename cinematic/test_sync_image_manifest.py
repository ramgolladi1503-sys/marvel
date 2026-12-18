import csv
import hashlib
import io
import tempfile
import unittest
from pathlib import Path

from sync_image_manifest import render


FIELDS = ["rowType", "eventId", "pathIds", "timelineKind", "sourceId", "sourceDetail",
          "assetType", "assetPath", "assetSha256", "assetStatus", "reviewStatus",
          "approvalStatus", "countsAsImage", "countsAsEventCoverage", "missingAsset",
          "panelIds", "sourceDetailSha256", "sourceFileHashes"]


def csv_text(rows):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


class ImageManifestSyncTests(unittest.TestCase):
    def test_adds_candidates_preserves_history_and_applies_slate_policy(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            a, b = root / "a.png", root / "b.png"
            a.write_bytes(b"scene-a")
            b.write_bytes(b"scene-b")
            sha_a = hashlib.sha256(a.read_bytes()).hexdigest()
            sha_b = hashlib.sha256(b.read_bytes()).hexdigest()
            master = {"events": [
                {"eventId": "a", "pathIds": ["p"], "source": {"timelineKind": "recap", "sourceEventText": "Beat A"},
                 "assets": {"imageCandidates": [{"path": "a.png", "sha256": sha_a, "exists": True, "status": "HOLD"}],
                            "storyboardPanels": [{"panelId": "a/1"}]}},
                {"eventId": "b", "pathIds": ["p"], "source": {"timelineKind": "recap", "sourceEventText": "Beat B"},
                 "assets": {"imageCandidates": [{"path": "b.png", "sha256": sha_b, "exists": True, "status": "HOLD"}],
                            "storyboardPanels": [{"panelId": "b/1"}]}},
            ]}
            contracts = {"a": {"source": {"id": "a", "visible_set_policy": "Provisional study"}},
                         "b": {"source": {"id": "b", "visible_set_policy": "Neutral production slate only"}}}
            old = {field: "" for field in FIELDS}
            old.update({"rowType": "ASSET", "eventId": "legacy", "assetType": "EXCLUDED_FIDELITY",
                        "assetPath": "legacy.png", "assetSha256": "old-hash"})
            missing = {field: "" for field in FIELDS}
            missing.update({"rowType": "EVENT", "eventId": "a", "assetType": "MISSING_IMAGE",
                            "missingAsset": "true"})
            text, counts = render(csv_text([old, missing]), master, contracts, {"source": "hash"}, root=root)
            rows = list(csv.DictReader(io.StringIO(text, newline="")))
            self.assertEqual(counts["added"], 2)
            self.assertTrue(any(r["eventId"] == "legacy" and r["assetSha256"] == "old-hash" for r in rows))
            self.assertFalse(any(r["eventId"] == "a" and r["assetType"] == "MISSING_IMAGE" for r in rows))
            self.assertEqual(next(r for r in rows if r["eventId"] == "a")["countsAsEventCoverage"], "true")
            self.assertEqual(next(r for r in rows if r["eventId"] == "b")["countsAsEventCoverage"], "false")

    def test_rejects_candidate_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "bad.png").write_bytes(b"actual")
            master = {"events": [{"eventId": "a", "pathIds": [], "source": {},
                "assets": {"imageCandidates": [{"path": "bad.png", "sha256": "0" * 64}], "storyboardPanels": []}}]}
            with self.assertRaisesRegex(ValueError, "file/hash invalid"):
                render(csv_text([]), master, {"a": {"source": {"id": "a"}}}, {}, root=root)

    def test_exact_fidelity_exclusion_is_retained_but_not_counted(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            old, new = root / "old.png", root / "new.png"
            old.write_bytes(b"superseded image")
            new.write_bytes(b"replacement image")
            old_sha = hashlib.sha256(old.read_bytes()).hexdigest()
            new_sha = hashlib.sha256(new.read_bytes()).hexdigest()
            prior = {field: "" for field in FIELDS}
            prior.update({"rowType": "ASSET", "eventId": "a", "assetType": "IMAGE_CANDIDATE",
                          "assetPath": "old.png", "assetSha256": old_sha,
                          "assetStatus": "HOLD_SOURCE_FIDELITY_REVIEW",
                          "approvalStatus": "NOT_APPROVED", "countsAsImage": "true",
                          "countsAsEventCoverage": "true"})
            master = {"events": [{"eventId": "a", "pathIds": ["p"], "source": {"sourceEventText": "Beat"},
                "assets": {"imageCandidates": [{"path": "new.png", "sha256": new_sha,
                    "status": "HOLD_SOURCE_FIDELITY_REVIEW"}], "storyboardPanels": []}}]}
            contracts = {"a": {"source": {"id": "a", "visible_set_policy": "Provisional study"}}}
            exclusions = [{"eventId": "a", "image": "old.png", "sha256": old_sha}]
            text, counts = render(csv_text([prior]), master, contracts, {}, exclusions, root=root)
            rows = list(csv.DictReader(io.StringIO(text, newline="")))
            archived = next(row for row in rows if row["assetPath"] == "old.png")
            replacement = next(row for row in rows if row["assetPath"] == "new.png")
            self.assertEqual(archived["assetType"], "EXCLUDED_FIDELITY")
            self.assertEqual(archived["countsAsEventCoverage"], "false")
            self.assertEqual(archived["approvalStatus"], "NOT_APPROVED")
            self.assertEqual(replacement["assetType"], "IMAGE_CANDIDATE")
            self.assertEqual(counts["excludedCandidatesRetained"], 1)

    def test_fidelity_exclusion_identity_mismatch_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            image = root / "old.png"
            image.write_bytes(b"old")
            digest = hashlib.sha256(image.read_bytes()).hexdigest()
            prior = {field: "" for field in FIELDS}
            prior.update({"rowType": "ASSET", "eventId": "a", "assetType": "IMAGE_CANDIDATE",
                          "assetPath": "old.png", "assetSha256": digest})
            exclusion = [{"eventId": "other", "image": "old.png", "sha256": digest}]
            with self.assertRaisesRegex(ValueError, "Fidelity exclusion identity mismatch"):
                render(csv_text([prior]), {"events": []}, {}, {}, exclusion, root=root)


if __name__ == "__main__":
    unittest.main()
