import unittest

from validate_master_storyboard_package import open_gates


class OpenGateSummaryTests(unittest.TestCase):
    def test_open_gates_use_current_coverage_counts(self):
        counts = {
            "eventsWithoutIndexedImage": 1635,
            "neutralSlatesNotCountedAsArt": 1590,
            "eventsWithoutImageOrSlate": 45,
            "manualEditorialReview": 34,
            "generationBlocked": 8,
            "safetyNoRetry": 3,
            "eligibleImageJobs": 0,
            "directionRequiredJobs": 0,
            "candidateHeldQueueRows": 213,
        }

        rendered = "\n".join(open_gates(counts))

        self.assertIn("1635 events have no permitted indexed scene image", rendered)
        self.assertIn("1590 linked neutral slates", rendered)
        self.assertIn("45 events have neither scene image nor slate", rendered)
        self.assertIn("34 manual clarification, 8 blocked, 3 safety no-retry", rendered)
        self.assertIn("0 eligible generation jobs", rendered)
        self.assertNotIn("957 events", rendered)
        self.assertNotIn("56 need editorial", rendered)


if __name__ == "__main__":
    unittest.main()
