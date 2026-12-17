import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from import_reviewed_scenes import DEST, prepare


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)
        def write(path, value):
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(value))
        sha = lambda b: hashlib.sha256(b).hexdigest()
        self.sha = sha
        write("data/R15_scene_contracts.json", {"w1-1": {"source": {"source_detail": "A scene", "source_page": 1}}})
        write("docs/preproduction/CINEMATIC_INDEX.json", {"events": {"w1-1": {"art": []}}})
        write("cinematic/blocked-scenes.json", {})
        write("cinematic/art_policy.json", {"blockedSha256": [], "blockedPaths": []})
        write("cinematic/reviewed-art.json", {})
        write("cinematic/fidelity_exclusions.json", [])
        write(DEST / "provenance.json", [])
        folder = Path("docs/preproduction/held-candidates/20261218-scene-w1-1")
        write(folder / "manifest.json", dict(eventId="w1-1", sourceDetail="A scene", sourcePage=1,
              sourceDetailSha256=sha(b"A scene"), sha256=sha(b"image"), prompt="brief", limitations="unverified"))
        (self.root / folder / "w1-1.png").write_bytes(b"image")

    def test_valid_dry_run(self):
        rows, additions = prepare(self.root, ["w1-1"])
        self.assertEqual(rows, [])
        self.assertEqual(additions[0][2]["status"], "SOURCE_FIDELITY_REVIEW_REQUIRED")
        self.assertFalse(additions[0][1].exists())

    def test_excluded_candidate_rejected(self):
        manifest = self.root / "docs/preproduction/held-candidates/20261218-scene-w1-1/manifest.json"
        data = json.loads(manifest.read_text())
        data["status"] = "EXCLUDED_FIDELITY"
        manifest.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            prepare(self.root, ["w1-1"])

    def test_duplicate_id_rejected(self):
        with self.assertRaises(ValueError):
            prepare(self.root, ["w1-1", "w1-1"])

    def test_changed_image_rejected(self):
        image = next(self.root.rglob("w1-1.png"))
        image.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            prepare(self.root, ["w1-1"])

    def test_blocked_event_rejected(self):
        (self.root / "cinematic/blocked-scenes.json").write_text('{"w1-1": "held"}')
        with self.assertRaises(ValueError):
            prepare(self.root, ["w1-1"])

    def revision_fixture(self):
        destination = self.root / DEST
        original = destination / "w1-1.png"
        original.write_bytes(b"old image")
        relative = str(original.relative_to(self.root))
        (destination / "provenance.json").write_text(json.dumps([
            {"eventId": "w1-1", "file": original.name}]))
        (self.root / "cinematic/fidelity_exclusions.json").write_text(json.dumps([
            {"eventId": "w1-1", "image": relative, "sha256": self.sha(b"old image"),
             "reason": "Wrong setting"}]))
        folder = self.root / "docs/preproduction/held-candidates/revision-w1-1"
        folder.mkdir()
        (folder / "w1-1.png").write_bytes(b"image")
        manifest = self.root / "docs/preproduction/held-candidates/20261218-scene-w1-1/manifest.json"
        (folder / "manifest.json").write_bytes(manifest.read_bytes())
        return original, folder

    def test_revision_preserves_original_and_uses_unique_name(self):
        original, folder = self.revision_fixture()
        rows, additions = prepare(self.root, ["w1-1"], {"w1-1": folder.name})
        _, target, row = additions[0]
        self.assertEqual(target.name, "w1-1-r" + self.sha(b"image")[:16] + ".png")
        self.assertEqual(row["supersedesExcluded"], [str(original.relative_to(self.root))])
        self.assertEqual(original.read_bytes(), b"old image")
        self.assertFalse(target.exists())
        self.assertEqual(len(rows), 1)

    def test_revision_requires_intact_exclusion(self):
        original, folder = self.revision_fixture()
        original.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            prepare(self.root, ["w1-1"], {"w1-1": folder.name})

    def test_revision_rejects_excluded_hash(self):
        _, folder = self.revision_fixture()
        (folder / "w1-1.png").write_bytes(b"old image")
        manifest = folder / "manifest.json"
        data = json.loads(manifest.read_text())
        data["sha256"] = self.sha(b"old image")
        manifest.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            prepare(self.root, ["w1-1"], {"w1-1": folder.name})

    def test_revision_rejects_escape_or_default_directory(self):
        self.revision_fixture()
        for folder in ("../revision-w1-1", "20261218-scene-w1-1"):
            with self.subTest(folder=folder), self.assertRaises(ValueError):
                prepare(self.root, ["w1-1"], {"w1-1": folder})

    def test_revision_requires_exclusion(self):
        with self.assertRaises(ValueError):
            prepare(self.root, ["w1-1"], {"w1-1": "revision-w1-1"})

    def test_revision_rejects_image_escape(self):
        _, folder = self.revision_fixture()
        manifest = folder / "manifest.json"
        data = json.loads(manifest.read_text())
        data["image"] = "../20261218-scene-w1-1/w1-1.png"
        manifest.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            prepare(self.root, ["w1-1"], {"w1-1": folder.name})


if __name__ == "__main__":
    unittest.main()
