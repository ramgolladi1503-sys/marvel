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


if __name__ == "__main__":
    unittest.main()
