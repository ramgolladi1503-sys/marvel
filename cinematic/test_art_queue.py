import json
import tempfile
import unittest
from pathlib import Path
from build_art_queue import build


class ArtQueueTest(unittest.TestCase):
    def test_holds_and_existing_art(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'cinematic').mkdir()
            (root / 'cinematic/blocked-scenes.json').write_text(json.dumps({'b': 'held'}))
            events = {x: {'id': x, 'unit': 'w', 'title': 'title', 'sourcePage': 1,
                          'sourceUrl': 'source', 'detail': 'detail', 'location': 'place'}
                      for x in 'abc'}
            (root / 'CINEMATIC_INDEX.json').write_text(json.dumps({'events': events}))
            (root / 'CINEMATIC_ART_MAP.json').write_text(json.dumps({'events': {'a': ['image']}}))
            jobs = build(root, root)['jobs']
            self.assertEqual([j['eventId'] for j in jobs], ['b', 'c'])
            self.assertEqual([j['status'] for j in jobs], ['MANUAL_REVIEW', 'DIRECTION_REQUIRED'])

    def test_id_mismatch_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'cinematic').mkdir()
            (root / 'cinematic/blocked-scenes.json').write_text('{}')
            (root / 'CINEMATIC_INDEX.json').write_text('{"events":{"a":{"id":"b"}}}')
            (root / 'CINEMATIC_ART_MAP.json').write_text('{"events":{}}')
            with self.assertRaises(ValueError):
                build(root, root)


if __name__ == '__main__':
    unittest.main()
