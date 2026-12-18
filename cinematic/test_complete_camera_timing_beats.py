"""Regression checks for proposed event camera timing phase coverage."""
import unittest

from complete_camera_timing_beats import BASIS, allocate, process


class CameraTimingBeatsTests(unittest.TestCase):
    def test_allocation_covers_duration_with_contiguous_phases(self):
        phases = allocate(4.5)
        self.assertEqual(len(phases), 3)
        self.assertEqual(phases[0]["start"], 0)
        self.assertEqual(phases[-1]["end"], 4.5)
        self.assertEqual(phases[0]["end"], phases[1]["start"])
        self.assertEqual(phases[1]["end"], phases[2]["start"])

    def test_existing_timing_is_preserved_and_missing_timing_is_labeled(self):
        existing = [{"phase": "existing", "start": 0, "end": 2}]
        data = {"events": [
            {"eventId": "a", "durationSeconds": 2,
             "timingBeats": existing, "status": "SOURCE_CLARIFICATION_REQUIRED"},
            {"eventId": "b", "durationSeconds": 4,
             "status": "PROPOSED_REVIEW_REQUIRED"},
        ]}
        result, changed = process(data)
        self.assertEqual(changed, 1)
        self.assertEqual(result["events"][0]["timingBeats"], existing)
        self.assertEqual(result["events"][1]["timingBeatsBasis"], BASIS)
        self.assertEqual(result["events"][1]["status"], "PROPOSED_REVIEW_REQUIRED")

    def test_invalid_duration_fails_closed(self):
        for duration in (0, -1, None, True):
            with self.subTest(duration=duration), self.assertRaises(ValueError):
                allocate(duration)

    def test_duplicate_event_ids_fail_closed(self):
        data = {"events": [
            {"eventId": "same", "durationSeconds": 1},
            {"eventId": "same", "durationSeconds": 1},
        ]}
        with self.assertRaisesRegex(ValueError, "duplicate"):
            process(data)


if __name__ == "__main__":
    unittest.main()
