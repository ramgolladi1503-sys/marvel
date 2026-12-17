import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image
import import_checkpoint_batch as batch


class CheckpointBatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        def write(name, value):
            p = self.root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(value))
        write('data/R15_scene_contracts.json', {
            'w1-s1': {'source': {'id': 'w1-s1', 'visible_set_policy': 'Provisional study'}}})
        write('cinematic/art_policy.json', {'blockedSha256': []})
        write('cinematic/blocked-scenes.json', {})
        write('docs/preproduction/CHECKPOINT_REVIEW_INDEX.json', {'records': []})
        write('cinematic/visual_review_notes.json', {})
        write('cinematic/checkpoint_framing.json', {})
        (self.root / 'docs/preproduction/nonproduction-art-checkpoints').mkdir()
        image = self.root / 'input.png'
        Image.new('RGB', (8, 8), '#050811').save(image)
        self.recipe = {'batch': 'next-art-wave-test', 'records': [{
            'id': 'w1-s1', 'image': str(image), 'sha256': batch.sha(image),
            'focus': [.5, .4], 'prompt': 'A scene', 'observation': 'A visible action'}]}

    def tearDown(self):
        self.tmp.cleanup()

    def test_dry_run_and_write(self):
        self.assertEqual(batch.stage(self.root, self.recipe), 1)
        dest = self.root / 'docs/preproduction/nonproduction-art-checkpoints/next-art-wave-test'
        self.assertFalse(dest.exists())
        self.assertEqual(batch.stage(self.root, self.recipe, True), 1)
        self.assertTrue((dest / 'w1-s1.png').is_file())
        notes = json.loads((self.root / 'cinematic/visual_review_notes.json').read_text())
        self.assertFalse(notes['w1-s1']['productionApproved'])
        with self.assertRaises(ValueError):
            batch.stage(self.root, self.recipe, True)

    def test_duplicate_and_blocked_fail_before_write(self):
        self.recipe['records'].append(dict(self.recipe['records'][0]))
        with self.assertRaises(ValueError):
            batch.stage(self.root, self.recipe, True)
        self.recipe['records'].pop()
        (self.root / 'cinematic/art_policy.json').write_text(json.dumps({
            'blockedSha256': [self.recipe['records'][0]['sha256']]}))
        with self.assertRaises(ValueError):
            batch.stage(self.root, self.recipe, True)

    def test_failed_metadata_write_rolls_back(self):
        original = batch.atomic_write
        calls = 0
        def fail_once(path, data):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError('Simulated write failure')
            original(path, data)
        with patch.object(batch, 'atomic_write', side_effect=fail_once):
            with self.assertRaises(OSError):
                batch.stage(self.root, self.recipe, True)
        self.assertEqual(json.loads((self.root / 'cinematic/visual_review_notes.json').read_text()), {})
        self.assertFalse((self.root / 'docs/preproduction/nonproduction-art-checkpoints/next-art-wave-test').exists())


if __name__ == '__main__':
    unittest.main()
