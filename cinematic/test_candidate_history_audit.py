import unittest

import audit_candidate_history as audit


class CandidateHistoryAuditTest(unittest.TestCase):
    def test_counts_saved_distinct_images_without_claiming_attempt_totals(self):
        report = audit.build_report()
        self.assertEqual(report["status"], "INVENTORY_ONLY")
        self.assertGreater(report["sourceEventsWithSavedCandidates"], 0)
        self.assertEqual(
            report["sourceEventsWithOneSavedImage"]
            + report["sourceEventsWithMultipleDistinctSavedImages"],
            report["sourceEventsWithSavedCandidates"],
        )
        self.assertIn("not total image-generation attempts", " ".join(report["limitations"]))
        self.assertEqual(report["sourceEventsWithFiveOrMoreDistinctSavedImages"], 0)


if __name__ == "__main__":
    unittest.main()
