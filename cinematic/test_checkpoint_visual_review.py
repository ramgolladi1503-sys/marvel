"""Check hash-bound visual notes and prevent rejected studies entering playback."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))


class CheckpointVisualReviewTests(unittest.TestCase):
    def test_rejected_images_are_blocked_and_absent_from_playback(self):
        rejected = read('docs/preproduction/excluded-art/20261217-18s/review.json')['records']
        policy = read('cinematic/art_policy.json')
        playable = read('docs/preproduction/CHECKPOINT_REVIEW_INDEX.json')['records']
        for row in rejected:
            with self.subTest(event=row['id']):
                self.assertIn(row['sha256'], policy['blockedSha256'])
                self.assertNotIn(row['sha256'], {r['sha256'] for r in playable})
                image = ROOT / 'docs/preproduction/excluded-art/20261217-18s' / row['filename']
                self.assertEqual(hashlib.sha256(image.read_bytes()).hexdigest(), row['sha256'])

    def test_review_notes_bind_to_current_images_without_approval(self):
        notes = read('cinematic/visual_review_notes.json')
        playable = {r['id']: r for r in read('docs/preproduction/CHECKPOINT_REVIEW_INDEX.json')['records']}
        for event, note in notes.items():
            with self.subTest(event=event):
                row = playable[event]
                self.assertEqual(row['sha256'], note['sha256'])
                self.assertEqual(row['visualReview'], note)
                self.assertFalse(note['productionApproved'])
                self.assertTrue(note['observation'].strip())


if __name__ == '__main__':
    unittest.main()
