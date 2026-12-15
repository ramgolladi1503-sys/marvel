import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from review_decisions import record


class ReviewDecisionTests(unittest.TestCase):
    def test_hash_and_policy_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'cinematic').mkdir()
            (root / 'docs/preproduction').mkdir(parents=True)
            image = root / 'study.png'
            image.write_bytes(b'test fixture')
            sha = hashlib.sha256(image.read_bytes()).hexdigest()
            index = {'events': {'w1-1': {'sourcePage': 1, 'art': [
                {'image': 'study.png', 'sha256': sha, 'flagReview': 'PASS',
                 'status': 'HOLD_SOURCE_FIDELITY_REVIEW'}]}}}
            (root / 'docs/preproduction/CINEMATIC_INDEX.json').write_text(json.dumps(index))
            policy = root / 'cinematic/art_policy.json'
            policy.write_text(json.dumps({'blockedPaths': [], 'blockedSha256': []}))
            with self.assertRaises(ValueError):
                record(root, 'w1-1', 'wrong', 'recommend', 'Reviewer', 'Evidence')
            row = record(root, 'w1-1', sha, 'revise', 'Reviewer', 'Setting needs revision')
            self.assertEqual(row['effect'], 'RECOMMENDATION_ONLY_NO_PROMOTION')
            self.assertEqual(row['sourceStatus'], 'HOLD_SOURCE_FIDELITY_REVIEW')
            policy.write_text(json.dumps({'blockedPaths': ['study.png'], 'blockedSha256': []}))
            with self.assertRaises(ValueError):
                record(root, 'w1-1', sha, 'recommend', 'Reviewer', 'Evidence')
            output = root / 'docs/preproduction/cinematic-qa/review-decisions.jsonl'
            self.assertEqual(len(output.read_text().splitlines()), 1)


if __name__ == '__main__':
    unittest.main()
