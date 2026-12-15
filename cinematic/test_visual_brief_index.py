import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from build_visual_brief_index import build


class BriefIndexTest(unittest.TestCase):
    def test_duplicate_across_batches_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'cinematic').mkdir()
            (root / 'data').mkdir()
            (root / 'docs/preproduction').mkdir(parents=True)
            (root / 'data/R15_scene_contracts.json').write_text(json.dumps(
                {'a': {'source': {'source_detail': 'Room', 'source_page': 1}}}))
            (root / 'docs/preproduction/CINEMATIC_ART_QUEUE.json').write_text(
                json.dumps({'jobs': [{'eventId': 'a'}]}))
            doc = {'version': 1, 'events': [{
                'eventId': 'a', 'sourcePage': 1,
                'sourceDetailSha256': hashlib.sha256(b'Room').hexdigest(),
                'status': 'MANUAL_REVIEW', 'beat': None, 'composition': None,
                'camera': None, 'interaction': None, 'soundOrReviewReason': 'Review'
            }]}
            for name in ('next_visual_briefs.json', 'visual_briefs_batch_002.json'):
                (root / 'cinematic' / name).write_text(json.dumps(doc))
            with self.assertRaisesRegex(ValueError, 'Duplicate brief'):
                build(root)


if __name__ == '__main__':
    unittest.main()
