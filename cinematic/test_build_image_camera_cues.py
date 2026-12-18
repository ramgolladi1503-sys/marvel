import hashlib
import tempfile
import unittest
from pathlib import Path

from build_image_camera_cues import build


class ImageCameraCueTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.asset = self.root / "scene.png"
        self.asset.write_bytes(b"held image bytes")
        self.sha = hashlib.sha256(self.asset.read_bytes()).hexdigest()

    def tearDown(self):
        self.temp.cleanup()

    def test_uses_panel_crop_without_approving_art_or_camera(self):
        camera = {"events": [{
            "eventId": "event-a", "status": "SOURCE_CLARIFICATION_REQUIRED",
            "movementType": "STATIC_SLATE", "durationSeconds": 4.5,
            "primarySubjectOrFocus": "old focus",
        }]}
        master = {"events": [{
            "eventId": "event-a", "readiness": {"imageApproval": "NOT_APPROVED"},
            "assets": {
                "imageCandidates": [{"path": "scene.png", "sha256": self.sha}],
                "storyboardPanels": [{
                    "panelId": "event-a/1", "image": "scene.png", "imageSha256": self.sha,
                    "status": "HOLD_SOURCE_FIDELITY_REVIEW",
                    "directorCue": {
                        "focus": "lit doorway", "mode": "IMAGE_CROP_PROPOSAL",
                        "normalizedTiming": [0, 0.6, 1], "scale": [1, 1.04, 1.04],
                    },
                }],
            },
        }]}
        result, count = build(camera, master, self.root)
        cue = result["events"][0]
        self.assertEqual(count, 1)
        self.assertEqual(cue["status"], "SOURCE_CLARIFICATION_REQUIRED")
        self.assertEqual(cue["movementType"], "2D_IMAGE_CROP_PROPOSAL")
        self.assertEqual(cue["primarySubjectOrFocus"], "lit doorway")
        self.assertEqual(cue["imageCameraProposal"]["imageSha256"], self.sha)
        self.assertEqual(cue["imageCameraProposal"]["status"], "PROPOSED_REVIEW_REQUIRED")
        self.assertEqual(cue["imageCameraProposal"]["keyframes"][-1]["at"], 1)

    def test_no_image_event_remains_static_and_unmodified(self):
        cue = {"eventId": "event-b", "movementType": "STATIC_SLATE",
               "imageSpaceMovement": "None. Keep the slate static."}
        camera = {"events": [cue.copy()]}
        master = {"events": [{"eventId": "event-b", "assets": {
            "imageCandidates": [], "storyboardPanels": [],
        }}]}
        result, count = build(camera, master, self.root)
        self.assertEqual(count, 0)
        self.assertEqual(result["events"][0], cue)

    def test_neutral_slate_policy_removes_stale_scene_crop(self):
        camera = {"events": [{
            "eventId": "event-slate", "durationSeconds": 4.0,
            "movementType": "2D_IMAGE_CROP_PROPOSAL",
            "imageSpaceMovement": "Apply image crop proposal.",
            "imageCameraProposal": {"status": "PROPOSED_REVIEW_REQUIRED"},
        }]}
        master = {"events": [{
            "eventId": "event-slate",
            "assets": {
                "neutralVisualTreatment": {"countsAsEventArtwork": False},
                "imageCandidates": [{"path": "scene.png", "sha256": self.sha}],
                "storyboardPanels": [{
                    "panelId": "event-slate/1", "image": "scene.png",
                    "imageSha256": self.sha,
                }],
            },
        }]}
        result, count = build(camera, master, self.root)
        cue = result["events"][0]
        self.assertEqual(count, 1)
        self.assertNotIn("imageCameraProposal", cue)
        self.assertEqual(cue["movementType"], "STATIC_SLATE")
        self.assertIn("no location", cue["imageSpaceMovement"])

    def test_rejects_hash_mismatch(self):
        camera = {"events": [{"eventId": "event-a", "durationSeconds": 4.5}]}
        master = {"events": [{"eventId": "event-a", "assets": {
            "imageCandidates": [{"path": "scene.png", "sha256": "0" * 64}],
            "storyboardPanels": [{"panelId": "event-a/1", "image": "scene.png",
                                  "imageSha256": "0" * 64, "directorCue": {}}],
        }}]}
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            build(camera, master, self.root)


if __name__ == "__main__":
    unittest.main()
