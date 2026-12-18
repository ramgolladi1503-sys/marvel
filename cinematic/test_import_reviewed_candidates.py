"""Exercise the held-candidate importer against isolated synthetic fixtures."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
import import_reviewed_candidates as importer

class ImportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=importer.ROOT.parent / 'checkpoints')
        self.base = Path(self.tmp.name)
        self.root = self.base / 'production'
        self.candidates = self.root / 'docs/preproduction/held-candidates'
        self.package = self.candidates / 'sample'
        self.checkpoints = self.base / 'checkpoints'
        self.review = self.checkpoints / 'review.json'
        self.policy = self.root / 'cinematic/source_audit_policy.json'
        self.art = self.root / 'docs/preproduction/cinematic-art'
        self.audits = self.root / 'docs/preproduction/cinematic-qa'
        for path in (self.package, self.checkpoints, self.policy.parent,
                     self.root / 'data', self.root / 'docs/preproduction', self.audits):
            path.mkdir(parents=True, exist_ok=True)
        image = self.package / 'w1-1.png'
        Image.new('RGB', (2, 2), '#050811').save(image)
        digest = importer.sha(image)
        source = {'source_page': 1, 'source_detail': 'A quiet arrival'}
        def write(path, data):
            path.write_text(json.dumps(data))
        write(self.root / 'data/R15_scene_contracts.json', {'w1-1': {'source': source}})
        write(self.root / 'docs/preproduction/CINEMATIC_INDEX.json', {'events': {'w1-1': {'art': []}}})
        write(self.root / 'cinematic/blocked-scenes.json', {})
        write(self.root / 'cinematic/art_policy.json', {'blockedSha256': [], 'blockedPaths': []})
        write(self.policy, {'holdAudits': []})
        write(self.package / 'manifest.json', {'records': [{
            'eventId': 'w1-1', 'file': image.name, 'sha256': digest, 'dimensions': [2, 2],
            'source': source, 'prompt': 'Synthetic test fixture', 'existingArtworkSha256': [],
            'status': 'CANDIDATE_REVIEW_REQUIRED', 'approval': 'NONE'}]})
        self.finding = {'eventId': 'w1-1', 'sha256': digest, 'decision': 'ELIGIBLE_HOLD',
                        'flagReview': 'PASS', 'inspection': 'Synthetic test observation'}
        write(self.review, {'records': [self.finding]})
        self.write = write
        self.patches = patch.multiple(importer, ROOT=self.root, ART=self.art, POLICY=self.policy,
            AUDITS=self.audits, CANDIDATES=self.candidates, CHECKPOINTS=self.checkpoints)
        self.patches.start()

    def tearDown(self):
        self.patches.stop()
        self.tmp.cleanup()

    def invoke(self, *extra):
        args = ['importer', '--package', str(self.package), '--review', str(self.review),
                '--batch-id', 'test', *extra]
        with patch.object(sys, 'argv', args):
            importer.main()

    def test_dry_run_and_held_import(self):
        self.invoke()
        self.assertFalse(self.art.exists())
        self.invoke('--write')
        manifest = importer.read(self.art / 'reviewed-test/diorama/provenance.json')
        self.assertEqual(manifest[0]['approval'], 'NONE')
        audit = importer.read(self.audits / 'held-candidate-audit-test.json')
        self.assertEqual(audit['records'][0]['disposition'], 'HOLD_SOURCE_FIDELITY_REVIEW')
        self.assertEqual(importer.sha(self.root / audit['reviewFile']), audit['reviewSha256'])
        self.assertEqual(importer.sha(self.root / audit['packageManifest']), audit['packageManifestSha256'])
        with self.assertRaises(ValueError):
            self.invoke('--write')

    def test_pending_flag_and_changed_hash_fail_closed(self):
        self.finding['flagReview'] = 'PENDING'
        self.write(self.review, {'records': [self.finding]})
        with self.assertRaises(ValueError):
            self.invoke('--write')
        self.finding['flagReview'] = 'PASS'
        self.finding['sha256'] = '0' * 64
        self.write(self.review, {'records': [self.finding]})
        with self.assertRaises(ValueError):
            self.invoke('--write')
        self.assertFalse(self.art.exists())

    def test_external_policy_change_is_preserved_on_rollback(self):
        original_write = importer.atomic_write
        external = b'{"holdAudits":[],"external":true}'
        def change_policy_after_provenance(path, data):
            original_write(path, data)
            if path.name == 'provenance.json':
                self.policy.write_bytes(external)
        with patch.object(importer, 'atomic_write', side_effect=change_policy_after_provenance):
            with self.assertRaises(ValueError):
                self.invoke('--write')
        self.assertEqual(self.policy.read_bytes(), external)
        self.assertFalse((self.art / 'reviewed-test').exists())
        self.assertFalse((self.audits / 'held-candidate-audit-test.json').exists())
        self.assertFalse((self.audits / 'visual-reviews/test.json').exists())

    def test_excluded_candidate_never_imported(self):
        self.finding['decision'] = 'EXCLUDE'
        self.write(self.review, {'records': [self.finding]})
        with self.assertRaises(ValueError):
            self.invoke('--write')
        self.assertFalse(self.art.exists())

    def test_neutral_slate_only_source_rejects_scene_art(self):
        self.write(self.root / 'data/R15_scene_contracts.json', {
            'w1-1': {'source': {
                'source_page': 1,
                'source_detail': 'A quiet arrival',
                'visible_set_policy': 'Neutral production slate only; no location geometry.'
            }}
        })
        with self.assertRaisesRegex(ValueError, 'neutral production slate'):
            self.invoke('--write')
        self.assertFalse(self.art.exists())

if __name__ == '__main__':
    unittest.main()
