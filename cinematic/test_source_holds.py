"""Assert reviewed source mismatches cannot appear as ordinary scene art."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
read = lambda p: json.loads(p.read_text())
AUDITS = [
    'docs/preproduction/SERIES_VISUAL_SOURCE_AUDIT_25.json',
    'docs/preproduction/cinematic-art/stark/visual-source-audit-pilot20.json',
    'docs/preproduction/cinematic-art/worlds/diorama/SOURCE_FIDELITY_AUDIT_BATCH_02.json',
]

class SourceHoldTests(unittest.TestCase):
    def test_audited_images_are_held(self):
        index = read(ROOT / 'docs/preproduction/CINEMATIC_INDEX.json')['events']
        checked = 0
        for file in AUDITS:
            data = read(ROOT / file)
            for row in data.get('records', data.get('rows', [])):
                matches = [a for a in index[row['eventId']]['art'] if a['sha256'] == row['sha256']]
                self.assertEqual(len(matches), 1, row['eventId'])
                self.assertEqual(matches[0]['status'], 'HOLD_SOURCE_FIDELITY_REVIEW', row['eventId'])
                checked += 1
        self.assertEqual(checked, 70)

if __name__ == '__main__':
    unittest.main()
