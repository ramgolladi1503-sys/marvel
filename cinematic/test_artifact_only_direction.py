import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRE = ROOT / "docs/preproduction"


class ArtifactOnlyDirectionTest(unittest.TestCase):
    def test_w4_8_direction_matches_prop_only_artwork(self):
        contract = json.loads((ROOT / "data/R15_scene_contracts.json").read_text())["w4-8"]
        directions = json.loads((PRE / "STARK_SCENE_DIRECTION_W1_W5.json").read_text())["records"]
        source_direction = next(row for row in directions if row["eventId"] == "w4-8")
        director = json.loads((PRE / "CINEMATIC_DIRECTOR.json").read_text())
        scene = next(s for p in director["paths"] for s in p["recap"] if s["id"] == "w4-8")
        storyboard = json.loads((PRE / "CINEMATIC_STORYBOARD.json").read_text())
        panels = [p for path in storyboard["paths"] for p in path["panels"] if p["eventId"] == "w4-8"]

        self.assertEqual(contract["source"]["model_status"], "PROP_ONLY")
        self.assertEqual(contract["source"]["primary_asset"], "mjolnir")
        self.assertEqual(source_direction["camera"]["focus"], "isolated Mjolnir artifact")
        self.assertEqual(scene["progression"]["direction"], source_direction["camera"]["direction"])
        self.assertEqual(len(panels), 3)
        self.assertTrue(all(p["directorCue"]["focus"] == "isolated Mjolnir artifact" for p in panels))
        self.assertTrue(all("Thor" not in p["directorCue"]["direction"] for p in panels))
        self.assertEqual(len({p["imageSha256"] for p in panels}), 1)
        self.assertTrue(all(p["independentShot"] is False for p in panels))

    def test_w5_1_candidate_direction_tracks_visible_protective_action(self):
        directions = json.loads((PRE / "STARK_SCENE_DIRECTION_W1_W5.json").read_text())["records"]
        source_direction = next(row for row in directions if row["eventId"] == "w5-1")
        director = json.loads((PRE / "CINEMATIC_DIRECTOR.json").read_text())
        scene = next(s for p in director["paths"] for s in p["recap"] if s["id"] == "w5-1")
        self.assertEqual(source_direction["camera"]["focus"], "protective figure, recruits, and inert grenade")
        self.assertIn("do not imply a detonation", source_direction["camera"]["direction"])
        self.assertEqual(scene["sourceCamera"]["status"], "NO_MODEL")
        self.assertIn("Location not supplied", scene["location"])
        self.assertEqual(scene["artStatus"], "HOLD_SOURCE_FIDELITY_REVIEW")
        self.assertNotEqual(scene["status"], "APPROVED")

    def test_w5_5_through_w5_8_anchors_match_visible_candidate_subjects(self):
        directions = json.loads((PRE / "STARK_SCENE_DIRECTION_W1_W5.json").read_text())["records"]
        director = json.loads((PRE / "CINEMATIC_DIRECTOR.json").read_text())
        expected = {
            "w5-5": ("observer silhouette and captive behind generic bars", "observer and captive silhouettes"),
            "w5-6": ("opened gate and figures at the rescue threshold", "opened gate and rescue threshold"),
            "w5-7": ("small falling silhouette beside the mountain railcar", "falling silhouette beside railcar"),
            "w5-8": ("glowing blue cube in the shadowed figure’s hands", "glowing cube and shadowed hands"),
        }
        for event_id, (focus, anchor) in expected.items():
            with self.subTest(event_id=event_id):
                source = next(row for row in directions if row["eventId"] == event_id)
                scene = next(s for p in director["paths"] for s in p["recap"] if s["id"] == event_id)
                self.assertEqual(source["camera"]["focus"], focus)
                self.assertEqual(scene["cameraProposal"]["focus"], focus)
                self.assertEqual(scene["progression"]["attentionAnchor"], anchor)
                self.assertEqual(scene["artStatus"], "HOLD_SOURCE_FIDELITY_REVIEW")
                self.assertEqual(scene["sourceCamera"]["status"], "NO_MODEL")

    def test_w5_9_direction_tracks_neutral_slate_without_canonical_claims(self):
        contract = json.loads((ROOT / "data/R15_scene_contracts.json").read_text())["w5-9"]
        directions = json.loads((PRE / "STARK_SCENE_DIRECTION_W1_W5.json").read_text())["records"]
        source = next(row for row in directions if row["eventId"] == "w5-9")
        director = json.loads((PRE / "CINEMATIC_DIRECTOR.json").read_text())
        scene = next(s for p in director["paths"] for s in p["recap"] if s["id"] == "w5-9")
        storyboard = json.loads((PRE / "CINEMATIC_STORYBOARD.json").read_text())
        panels = [p for path in storyboard["paths"] for p in path["panels"] if p["eventId"] == "w5-9"]

        expected = "neutral evidence aperture and anonymous dispersing silhouette"
        self.assertEqual(contract["source"]["visible_set_policy"], "Neutral production slate only; no location geometry or camera path asserted.")
        self.assertEqual(source["camera"]["focus"], expected)
        self.assertIn("Do not assert a verified likeness, location, aircraft", source["camera"]["direction"])
        self.assertEqual(scene["progression"]["attentionAnchor"], expected)
        self.assertEqual(scene["sourceCamera"]["status"], "NO_MODEL")
        self.assertEqual(scene["artStatus"], "HOLD_SOURCE_FIDELITY_REVIEW")
        self.assertEqual(len(panels), 3)
        self.assertTrue(all(p["directorCue"]["focus"] == expected for p in panels))
        self.assertTrue(all(p["independentShot"] is False for p in panels))

    def test_w6_12_marks_intermediate_portal_state_and_missing_route_targets(self):
        contract = json.loads((ROOT / "data/R15_scene_contracts.json").read_text())["w6-12"]
        interactions = json.loads((ROOT / "data/R10_interactions.json").read_text())["w6-12"]
        directions = json.loads((PRE / "STARK_SCENE_DIRECTION_W6_W10.json").read_text())["records"]
        source_direction = next(row for row in directions if row["eventId"] == "w6-12")
        director = json.loads((PRE / "CINEMATIC_DIRECTOR.json").read_text())
        scene = next(s for p in director["paths"] for s in p["recap"] if s["id"] == "w6-12")
        storyboard = json.loads((PRE / "CINEMATIC_STORYBOARD.json").read_text())
        panels = [p for path in storyboard["paths"] for p in path["panels"] if p["eventId"] == "w6-12"]

        self.assertEqual(contract["source"]["source_detail"], "Natasha closes the portal")
        self.assertEqual(interactions["next"], None)
        self.assertEqual(interactions["related"], [])
        self.assertEqual(source_direction["camera"]["focus"], "portal's narrowing luminous seam")
        self.assertIn("does not show the final closed state", source_direction["camera"]["direction"])
        self.assertIn("closed-portal image is required", scene["visualGap"])
        self.assertIn("no destination IDs", scene["visualGap"])
        self.assertNotIn("Natasha control room", scene["progression"]["direction"])
        self.assertEqual(len(panels), 3)
        self.assertTrue(all(p["directorCue"]["focus"] == "portal's narrowing luminous seam" for p in panels))
        self.assertEqual(len({p["imageSha256"] for p in panels}), 1)
        self.assertTrue(all(p["independentShot"] is False for p in panels))


if __name__ == "__main__":
    unittest.main()
