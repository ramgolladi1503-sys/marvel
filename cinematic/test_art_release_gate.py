import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from art_release_gate import evaluate
from review_decisions import record


class ArtGateTests(unittest.TestCase):
    def test_gate_requires_bound_review_and_never_releases(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'cinematic').mkdir()
            (root / 'docs/preproduction').mkdir(parents=True)
            image = root / 'study.png'
            image.write_bytes(b'fixture')
            sha = hashlib.sha256(image.read_bytes()).hexdigest()
            art = {'image': 'study.png', 'sha256': sha, 'flagReview': 'PASS'}
            (root / 'docs/preproduction/CINEMATIC_INDEX.json').write_text(
                json.dumps({'events': {'w1-1': {'art': [art]}}}))
            policy = root / 'cinematic/art_policy.json'
            policy.write_text(json.dumps({'blockedPaths': [], 'blockedSha256': []}))
            self.assertEqual(evaluate(root)[0]['state'], 'HOLD')
            record(root, 'w1-1', sha, 'recommend', 'Reviewer', 'Checked image')
            result = evaluate(root)[0]
            self.assertEqual(result['state'], 'READY_FOR_FOUNDER_REVIEW')
            self.assertFalse(result['productionReleaseAuthorized'])
            image.write_bytes(b'changed')
            self.assertIn('HASH_MISMATCH', evaluate(root)[0]['reasons'])
            image.write_bytes(b'fixture')
            policy.write_text(json.dumps({'blockedPaths': ['study.png'], 'blockedSha256': []}))
            self.assertIn('POLICY_BLOCKED', evaluate(root)[0]['reasons'])

    def test_unreviewed_flag_status_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'cinematic').mkdir()
            (root / 'docs/preproduction').mkdir(parents=True)
            sha = hashlib.sha256(b'x').hexdigest()
            (root / 'study.png').write_bytes(b'x')
            (root / 'cinematic/art_policy.json').write_text(json.dumps({'blockedPaths': [], 'blockedSha256': []}))
            (root / 'docs/preproduction/CINEMATIC_INDEX.json').write_text(json.dumps(
                {'events': {'e': {'art': [{'image': 'study.png', 'sha256': sha, 'flagReview': 'UNKNOWN'}]}}}))
            self.assertIn('FLAG_REVIEW_REQUIRED', evaluate(root)[0]['reasons'])


if __name__ == '__main__':
    unittest.main()
