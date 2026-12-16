"""Regression checks for the stored WebGL evidence audit."""
import unittest
from unittest.mock import patch
import audit_event_frames as audit


class EventFrameAuditTests(unittest.TestCase):
    def test_current_records_are_unapproved(self):
        result = audit.build()
        self.assertEqual(result['requiredPanelSlots'], result['sourceEvents'] * 3)
        self.assertEqual(result['storedFrameSlots'], result['eventsWithStoredEvidence'] * 3)
        self.assertEqual(result['approvedPanels'], 0)
        self.assertTrue(all(row['creativeApproval'] == 'NONE' for row in result['events']))

    def test_rejects_path_outside_checkout(self):
        with self.assertRaises(ValueError):
            audit.local_file('../outside.glb')

    def test_rejects_changed_asset_digest(self):
        with patch.object(audit, 'sha', return_value='0' * 64):
            with self.assertRaisesRegex(ValueError, 'Asset digest mismatch'):
                audit.build()

    def test_rejects_failed_draw_evidence(self):
        original = audit.read

        def corrupt(path):
            data = original(path)
            if path.name == 'manifest.json' and 'panels' in data:
                data['panels'][0]['evidence']['drawElements'] = 0
            return data

        with patch.object(audit, 'read', side_effect=corrupt):
            with self.assertRaisesRegex(ValueError, 'Insufficient stored WebGL evidence'):
                audit.build()


if __name__ == '__main__':
    unittest.main()
