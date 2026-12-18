import json
from pathlib import Path
import tempfile
import unittest

try:
    from .build_neutral_slates import build, render_svg, write
except ImportError:  # Support the repository's existing cinematic/ test invocation.
    from build_neutral_slates import build, render_svg, write


class NeutralSlateTests(unittest.TestCase):
    def fixture(self, root):
        (root / "data").mkdir()
        (root / "docs/preproduction").mkdir(parents=True)
        contracts = {
            "slate": {"source": {"visible_set_policy": "Neutral production slate only; no location geometry or camera path asserted."}},
            "scene": {"source": {"visible_set_policy": "Provisional study set_city; review required."}},
            "covered": {"source": {"visible_set_policy": "Neutral production slate only; no location geometry or camera path asserted."}},
        }
        index = {"events": {
            eid: {"id": eid, "title": "Example title", "detail": "A source beat", "kind": "recap"}
            for eid in contracts
        }}
        art = {"images": [{"eventId": "covered", "status": "HOLD_SOURCE_FIDELITY_REVIEW"}]}
        (root / "data/R15_scene_contracts.json").write_text(json.dumps(contracts))
        (root / "docs/preproduction/CINEMATIC_INDEX.json").write_text(json.dumps(index))
        (root / "docs/preproduction/CINEMATIC_ART_MAP.json").write_text(json.dumps(art))

    def test_neutral_policy_always_gets_slate_even_with_audit_candidate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.fixture(root)
            result = build(root)
            self.assertEqual({row["eventId"] for row in result["slates"]}, {"covered", "slate"})
            row = next(row for row in result["slates"] if row["eventId"] == "slate")
            self.assertFalse(row["countsForEventArtCoverage"])
            svg = render_svg(row["eventId"], row)
            import hashlib
            self.assertEqual(row["sha256"], hashlib.sha256(svg.encode()).hexdigest())
            self.assertIn("No location, staging, action, or camera path depicted", svg)
            self.assertIn("Neutral production slate", svg)
            self.assertNotIn("scene", [item["eventId"] for item in result["slates"]])

    def test_write_and_check_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.fixture(root)
            result = write(root)
            self.assertEqual(result["count"], 2)
            self.assertTrue((root / "docs/preproduction/neutral-slates/slate.svg").is_file())
            self.assertTrue((root / "docs/preproduction/NEUTRAL_SLATES.json").is_file())
            write(root, check=True)

    def test_unsafe_event_id_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.fixture(root)
            path = root / "docs/preproduction/CINEMATIC_INDEX.json"
            data = json.loads(path.read_text())
            data["events"]["../escape"] = {"id": "../escape"}
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                build(root)


if __name__ == "__main__":
    unittest.main()
