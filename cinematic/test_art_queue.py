import json
import tempfile
import unittest
from pathlib import Path
from build_art_queue import build


class ArtQueueTest(unittest.TestCase):
    @staticmethod
    def write_source_contracts(root, ids, policy='Provisional study set_lab; not an exact set. Preview in production mode only.'):
        directory = root / 'data'
        directory.mkdir(exist_ok=True)
        contracts = {eid: {'source': {'id': eid, 'visible_set_policy': policy}}
                     for eid in ids}
        (directory / 'R15_scene_contracts.json').write_text(json.dumps(contracts))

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
            self.write_source_contracts(root, events)
            jobs = build(root, root)['jobs']
            self.assertEqual([j['eventId'] for j in jobs], ['b', 'c'])
            self.assertEqual([j['status'] for j in jobs], ['MANUAL_REVIEW', 'DIRECTION_REQUIRED'])

    def test_rejected_generation_requires_manual_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'cinematic').mkdir()
            (root / 'cinematic/blocked-scenes.json').write_text('{}')
            (root / 'cinematic/generation_rejections.json').write_text('{"eventIds":["a"]}')
            event = {'id': 'a', 'unit': 'w', 'title': 'title', 'sourcePage': 1,
                     'sourceUrl': 'source', 'detail': 'detail', 'location': 'place'}
            (root / 'CINEMATIC_INDEX.json').write_text(json.dumps({'events': {'a': event}}))
            (root / 'CINEMATIC_ART_MAP.json').write_text('{"events":{}}')
            self.write_source_contracts(root, ['a'])
            job = build(root, root)['jobs'][0]
            self.assertEqual(job['status'], 'MANUAL_REVIEW')
            self.assertEqual(job['blockReason'], 'IMAGE_GENERATION_SAFETY_REJECTED_NO_RETRY')

    def test_manual_visual_brief_requires_editorial_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'cinematic').mkdir()
            (root / 'cinematic/blocked-scenes.json').write_text('{}')
            event = {'id': 'a', 'unit': 'w', 'title': 'title', 'sourcePage': 1,
                     'sourceUrl': 'source', 'detail': 'sensitive beat', 'location': 'place'}
            (root / 'CINEMATIC_INDEX.json').write_text(json.dumps({'events': {'a': event}}))
            (root / 'CINEMATIC_ART_MAP.json').write_text('{"events":{}}')
            self.write_source_contracts(root, ['a'])
            (root / 'cinematic/visual_briefs_batch_001.json').write_text(json.dumps(
                {'events': [{'eventId': 'a', 'status': 'MANUAL_REVIEW',
                             'soundOrReviewReason': 'Manual editorial review required.'}]}))
            job = build(root, root)['jobs'][0]
            self.assertEqual(job['status'], 'MANUAL_REVIEW')
            self.assertEqual(job['blockReason'],
                             'VISUAL_BRIEF_MANUAL_REVIEW: Manual editorial review required.')

    def test_direction_proposal_is_ready_for_art_not_more_direction(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'cinematic').mkdir()
            (root / 'cinematic/blocked-scenes.json').write_text('{}')
            event = {'id': 'a', 'unit': 'w', 'title': 'title', 'sourcePage': 1,
                     'sourceUrl': 'source', 'detail': 'quiet discussion', 'location': 'Lab'}
            (root / 'CINEMATIC_INDEX.json').write_text(json.dumps({'events': {'a': event}}))
            (root / 'CINEMATIC_ART_MAP.json').write_text('{"events":{}}')
            self.write_source_contracts(root, ['a'])
            (root / 'cinematic/visual_briefs_batch_001.json').write_text(json.dumps(
                {'events': [{'eventId': 'a', 'status': 'DIRECTION_PROPOSAL',
                             'composition': 'Two figures in a quiet lab.'}]}))
            job = build(root, root)['jobs'][0]
            self.assertEqual(job['status'], 'ART_REQUIRED')

    def test_neutral_slate_source_policy_holds_art_generation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'cinematic').mkdir()
            (root / 'cinematic/blocked-scenes.json').write_text('{}')
            event = {'id': 'a', 'unit': 'w', 'title': 'title', 'sourcePage': 1,
                     'sourceUrl': 'source', 'detail': 'quiet discussion', 'location': 'Lab'}
            (root / 'CINEMATIC_INDEX.json').write_text(json.dumps({'events': {'a': event}}))
            (root / 'CINEMATIC_ART_MAP.json').write_text('{"events":{}}')
            self.write_source_contracts(
                root, ['a'], 'Neutral production slate only; no location geometry or camera path asserted.')
            (root / 'cinematic/visual_briefs_batch_001.json').write_text(json.dumps(
                {'events': [{'eventId': 'a', 'status': 'DIRECTION_PROPOSAL',
                             'composition': 'Two figures in a quiet lab.'}]}))
            job = build(root, root)['jobs'][0]
            self.assertEqual(job['status'], 'MANUAL_REVIEW')
            self.assertEqual(job['blockReason'],
                             'R15_NEUTRAL_SLATE_ONLY: Neutral production slate only; no location geometry or camera path asserted.')

    def test_missing_r15_source_policy_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'cinematic').mkdir()
            (root / 'cinematic/blocked-scenes.json').write_text('{}')
            event = {'id': 'a', 'unit': 'w', 'title': 'title', 'sourcePage': 1,
                     'sourceUrl': 'source', 'detail': 'detail', 'location': 'place'}
            (root / 'CINEMATIC_INDEX.json').write_text(json.dumps({'events': {'a': event}}))
            (root / 'CINEMATIC_ART_MAP.json').write_text('{"events":{}}')
            self.write_source_contracts(root, [])
            with self.assertRaisesRegex(ValueError, 'R15 source policy absent'):
                build(root, root)

    def test_excluded_image_does_not_suppress_replacement_job(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'cinematic').mkdir()
            (root / 'cinematic/blocked-scenes.json').write_text('{}')
            event = {'id': 'a', 'unit': 'w', 'title': 'title', 'sourcePage': 1,
                     'sourceUrl': 'source', 'detail': 'relative pace', 'location': 'Office'}
            (root / 'CINEMATIC_INDEX.json').write_text(json.dumps({'events': {'a': event}}))
            (root / 'CINEMATIC_ART_MAP.json').write_text(json.dumps({
                'events': {'a': ['excluded.png']},
                'images': [{'file': 'excluded.png', 'eventId': 'a',
                            'status': 'EXCLUDED_FIDELITY'}]}))
            self.write_source_contracts(root, ['a'])
            (root / 'cinematic/visual_briefs_batch_001.json').write_text(json.dumps(
                {'events': [{'eventId': 'a', 'status': 'DIRECTION_PROPOSAL',
                             'composition': 'Show relative pace in a generic office.'}]}))
            job = build(root, root)['jobs'][0]
            self.assertEqual(job['status'], 'ART_REQUIRED')

    def test_id_mismatch_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'cinematic').mkdir()
            (root / 'cinematic/blocked-scenes.json').write_text('{}')
            (root / 'CINEMATIC_INDEX.json').write_text('{"events":{"a":{"id":"b"}}}')
            (root / 'CINEMATIC_ART_MAP.json').write_text('{"events":{}}')
            self.write_source_contracts(root, ['a'])
            with self.assertRaises(ValueError):
                build(root, root)

    def test_authored_candidate_remains_in_queue_without_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'cinematic').mkdir()
            (root / 'cinematic/blocked-scenes.json').write_text(json.dumps({'c': 'held'}))
            events = {x: {'id': x, 'unit': 'w', 'title': 'title', 'sourcePage': 1,
                          'sourceUrl': 'source', 'detail': 'detail', 'location': 'place'}
                      for x in 'abcd'}
            (root / 'CINEMATIC_INDEX.json').write_text(json.dumps({'events': events}))
            (root / 'CINEMATIC_ART_MAP.json').write_text(json.dumps(
                {'events': {x: ['image'] for x in 'abc'}}))
            self.write_source_contracts(root, events)
            (root / 'cinematic/next_visual_briefs.json').write_text(json.dumps(
                {'events': [{'eventId': x} for x in 'bc']}))
            jobs = build(root, root)['jobs']
            self.assertEqual([j['eventId'] for j in jobs], ['b', 'c', 'd'])
            self.assertEqual([j['status'] for j in jobs],
                             ['CANDIDATE_HELD', 'MANUAL_REVIEW', 'DIRECTION_REQUIRED'])
            self.assertEqual(jobs[1]['blockReason'], 'held')

    def test_duplicate_authored_ids_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'cinematic').mkdir()
            (root / 'cinematic/blocked-scenes.json').write_text('{}')
            (root / 'CINEMATIC_INDEX.json').write_text('{"events":{}}')
            (root / 'CINEMATIC_ART_MAP.json').write_text('{"events":{}}')
            self.write_source_contracts(root, [])
            (root / 'cinematic/next_visual_briefs.json').write_text(
                '{"events":[{"eventId":"a"},{"eventId":"a"}]}')
            with self.assertRaisesRegex(ValueError, 'duplicate brief ID'):
                build(root, root)


if __name__ == '__main__':
    unittest.main()
