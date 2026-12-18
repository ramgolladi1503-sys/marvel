import unittest

from build_master_storyboard_bible import build_path_sequences, image_coverage_exception


class BuildPathSequencesTests(unittest.TestCase):
    def test_neighbors_follow_only_their_declared_rail(self):
        paths = {
            'path-a': {
                'recap': ['a1', 'a2', 'a3'],
                'observations': ['a-s1', 'a-s2'],
            },
            'path-b': {'recap': ['b1', 'a2', 'b3'], 'observations': []},
        }

        result = build_path_sequences(paths)

        self.assertEqual(result['a1'][0]['previousEventId'], None)
        self.assertEqual(result['a1'][0]['nextEventId'], 'a2')
        self.assertEqual(result['a2'][0]['previousEventId'], 'a1')
        self.assertEqual(result['a2'][0]['nextEventId'], 'a3')
        self.assertEqual(result['a2'][1]['pathId'], 'path-b')
        self.assertEqual(result['a2'][1]['previousEventId'], 'b1')
        self.assertEqual(result['a2'][1]['nextEventId'], 'b3')
        self.assertEqual(result['a-s1'][0]['nextEventId'], 'a-s2')
        self.assertIsNone(result['a-s1'][0]['previousEventId'])
        self.assertEqual(result['a-s2'][0]['previousEventId'], 'a-s1')
        self.assertIsNone(result['a-s2'][0]['nextEventId'])


class ImageCoverageExceptionTests(unittest.TestCase):
    def test_held_art_does_not_clear_manual_review(self):
        result = image_coverage_exception(
            'w33-s3', [{'status': 'HOLD_SOURCE_FIDELITY_REVIEW'}], None, {},
            {'w33-s3': {'status': 'CANDIDATE_HELD'}},
            {'w33-s3': 'MANUAL_CLARIFICATION_REQUIRED'})
        self.assertEqual(result, 'MANUAL_CLARIFICATION_REQUIRED')

    def test_generic_queue_review_does_not_create_event_exception(self):
        result = image_coverage_exception(
            'w1-1', [{'status': 'HOLD_SOURCE_FIDELITY_REVIEW'}], None, {},
            {'w1-1': {'status': 'MANUAL_REVIEW', 'blockReason': 'VISUAL_BRIEF_MANUAL_REVIEW'}})
        self.assertIsNone(result)

    def test_neutral_slate_remains_an_explicit_non_art_exception(self):
        result = image_coverage_exception('w1-3', [], {'file': 'slate.png'}, {}, {})
        self.assertEqual(result, 'NEUTRAL_SLATE_ONLY')

    def test_blocked_event_is_not_made_ready_by_art(self):
        result = image_coverage_exception('blocked', [{'status': 'HOLD'}], None,
                                          {'blocked': 'RESTRICTED'}, {})
        self.assertEqual(result, 'BLOCKED')


if __name__ == '__main__':
    unittest.main()
