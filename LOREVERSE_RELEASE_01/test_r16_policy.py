import hashlib
import json
import unittest
from pathlib import Path

from r16_policy import (ART_STATUS, INDIVIDUAL_PREFLIGHT,
                        SOURCE_CLARIFICATION, can_preflight,
                        classification, validate_policy)

ROOT = Path(__file__).resolve().parents[1]


class R16PolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r15_path = ROOT / 'data/R15_scene_contracts.json'
        cls.contracts = json.loads(cls.r15_path.read_text())
        cls.policy = json.loads((ROOT / 'data/R16_scene_contracts.json').read_text())
        cls.blocked = set(json.loads((ROOT / 'cinematic/blocked-scenes.json').read_text()))
        cls.generation_holds = {r['eventId'] for r in json.loads(
            (ROOT / 'LOREVERSE_RELEASE_01/generation-holds.json').read_text())}

    def test_r16_scope_is_individual_preflight_only(self):
        validate_policy(self.policy, self.contracts,
                        hashlib.sha256(self.r15_path.read_bytes()).hexdigest(),
                        self.blocked | self.generation_holds,
                        json.loads((ROOT / 'cinematic/art_policy.json').read_text()))
        expected = {
            eid for eid, row in self.contracts.items()
            if row.get('source', {}).get('visible_set_policy', '').startswith(
                'Neutral production slate only')
        } - self.blocked - self.generation_holds
        self.assertEqual(set(self.policy['events']) - self.generation_holds, expected)
        self.assertNotIn('w1-3', self.policy['events'])
        self.assertNotIn('w2-5', self.policy['events'])
        self.assertNotIn('w2-10', self.policy['events'])
        self.assertTrue(all(row['generationAuthorized'] is False
                            for row in self.policy['events'].values()))
        self.assertEqual(classification('w33-s3', self.policy), SOURCE_CLARIFICATION)
        self.assertEqual(self.policy['provisionalArtworkStatus'], ART_STATUS)

    def test_provider_and_generation_holds_override_r16(self):
        event_id = next(iter(self.policy['events']))
        self.assertFalse(can_preflight(event_id, self.policy,
                                       {event_id}, set()))
        self.assertFalse(can_preflight(event_id, self.policy,
                                       set(), {event_id}))
        self.assertFalse(can_preflight('w33-s3', self.policy,
                                       set(), set()))
        self.assertFalse(can_preflight('w1-3', self.policy,
                                       set(), self.generation_holds))
        self.assertTrue(can_preflight(event_id, self.policy, set(), set()))

    def test_new_hold_preserves_historical_overlay(self):
        event_id = next(iter(self.policy['events']))
        holds = self.blocked | self.generation_holds | {event_id}
        validate_policy(self.policy, self.contracts,
                        hashlib.sha256(self.r15_path.read_bytes()).hexdigest(), holds)
        self.assertFalse(can_preflight(event_id, self.policy, set(), holds))

    def test_stale_r15_or_expanded_scope_fails_closed(self):
        stale = dict(self.policy, r15ContractsSha256='0' * 64)
        with self.assertRaisesRegex(ValueError, 'stale'):
            validate_policy(stale, self.contracts,
                            hashlib.sha256(self.r15_path.read_bytes()).hexdigest(),
                            self.blocked | self.generation_holds)
        expanded = dict(self.policy, events={**self.policy['events'], 'w33-s3': {}})
        with self.assertRaisesRegex(ValueError, 'exactly match'):
            validate_policy(expanded, self.contracts,
                            hashlib.sha256(self.r15_path.read_bytes()).hexdigest(),
                            self.blocked | self.generation_holds)


if __name__ == '__main__':
    unittest.main()
