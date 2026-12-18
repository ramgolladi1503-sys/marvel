import unittest

from build_master_storyboard_bible import build_path_sequences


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


if __name__ == '__main__':
    unittest.main()
