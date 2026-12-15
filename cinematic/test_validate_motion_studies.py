import hashlib
from pathlib import Path
import tempfile
import unittest

from validate_motion_studies import MODE, STATUS, validate


def digest(data):
    return hashlib.sha256(data).hexdigest()


def metadata(_):
    return {'streams': [
        {'codec_type': 'video', 'codec_name': 'h264', 'width': 1280, 'height': 720, 'duration': '6.00'},
        {'codec_type': 'audio', 'codec_name': 'aac', 'duration': '6.02'}],
        'format': {'duration': '6.02'}}


class MotionValidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        base = self.root / 'docs/preproduction'
        (base / 'cinematic-motion').mkdir(parents=True)
        (base / 'cinematic-audio').mkdir()
        (self.root / 'image.png').write_bytes(b'image')
        (base / 'cinematic-audio/score.wav').write_bytes(b'score')
        (base / 'cinematic-motion/e.mp4').write_bytes(b'clip')
        self.manifest = {'version': 1, 'mode': MODE, 'rows': [{
            'eventId': 'e', 'image': 'image.png', 'sha256': digest(b'image'),
            'sourceScore': 'cinematic-audio/score.wav', 'sourceScoreSha256': digest(b'score'),
            'clip': 'cinematic-motion/e.mp4', 'clipSha256': digest(b'clip'),
            'durationSeconds': 6, 'width': 1280, 'height': 720, 'status': STATUS}]}
        self.index = {'events': {'e': {'id': 'e', 'art': [
            {'image': 'image.png', 'sha256': digest(b'image'), 'flagReview': 'PASS'}]}}}
        self.director = {'paths': [{'recap': [{'id': 'e', 'sound': {
            'file': 'cinematic-audio/score.wav'}}], 'observations': []}]}
        self.policy = {'blockedPaths': [], 'blockedSha256': []}

    def check(self, probe=metadata):
        return validate(self.root, self.manifest, self.index, self.director, self.policy, probe)

    def test_valid_private_study(self):
        self.assertEqual(self.check(), [])

    def test_hash_source_policy_and_release(self):
        row = self.manifest['rows'][0]
        row['sourceScore'] = 'cinematic-audio/other.wav'
        self.assertTrue(self.check())
        row['sourceScore'] = 'cinematic-audio/score.wav'
        self.policy['blockedPaths'] = ['image.png']
        self.assertTrue(self.check())
        self.policy['blockedPaths'] = []
        row['approved'] = True
        self.assertTrue(self.check())
        row['approved'] = False
        row['sha256'] = '0' * 64
        self.assertTrue(self.check())

    def test_paths_duplicates_and_metadata(self):
        row = self.manifest['rows'][0]
        row['clip'] = '../../image.png'
        self.assertTrue(self.check())
        row['clip'] = 'cinematic-motion/e.mp4'
        self.manifest['rows'].append(dict(row))
        self.assertTrue(self.check())
        self.manifest['rows'].pop()
        def bad_probe(path):
            result = metadata(path)
            result['streams'][0]['duration'] = 'nan'
            return result
        self.assertTrue(self.check(bad_probe))
        def no_audio(path):
            result = metadata(path)
            result['streams'].pop()
            return result
        self.assertTrue(self.check(no_audio))


if __name__ == '__main__':
    unittest.main()
