"""Unit tests for the read-only visual brief validator."""
import copy
import hashlib
import unittest

from validate_visual_briefs import validate


class VisualBriefValidationTests(unittest.TestCase):
    def setUp(self):
        source = {'source_detail': 'A quiet room', 'source_page': 7}
        self.contracts = {'a': {'source': source}, 'b': {'source': source}}
        self.queue = {'jobs': [{'eventId': 'a'}, {'eventId': 'b'}]}
        digest = hashlib.sha256(b'A quiet room').hexdigest()
        proposal = dict(eventId='a', sourcePage=7, sourceDetailSha256=digest,
                        status='DIRECTION_PROPOSAL', beat='Beat', composition='Frame',
                        camera='Hold', interaction='Select', soundOrReviewReason='Room tone')
        manual = dict(eventId='b', sourcePage=7, sourceDetailSha256=digest,
                      status='MANUAL_REVIEW', beat=None, composition=None,
                      camera=None, interaction=None, soundOrReviewReason='Review staging')
        self.briefs = {'version': 1, 'events': [proposal, manual]}

    def test_valid(self):
        self.assertEqual(validate(self.briefs, self.contracts, self.queue), [])

    def test_source_change(self):
        self.contracts['a']['source'] = {'source_detail': 'Changed', 'source_page': 8}
        errors = validate(self.briefs, self.contracts, self.queue)
        self.assertTrue(any('digest mismatch' in e for e in errors))
        self.assertTrue(any('page mismatch' in e for e in errors))

    def test_order_and_duplicates(self):
        self.briefs['events'] = list(reversed(self.briefs['events']))
        self.briefs['events'].append(copy.deepcopy(self.briefs['events'][0]))
        errors = validate(self.briefs, self.contracts, self.queue)
        self.assertTrue(any('order mismatch' in e for e in errors))
        self.assertTrue(any('Duplicate brief' in e for e in errors))

    def test_status_and_required_fields(self):
        self.briefs['events'][0]['camera'] = ''
        self.briefs['events'][1]['beat'] = 'Unreviewed'
        self.briefs['events'][1]['status'] = 'APPROVED'
        errors = validate(self.briefs, self.contracts, self.queue)
        self.assertTrue(any('Missing camera' in e for e in errors))
        self.assertTrue(any('Unknown status' in e for e in errors))

    def test_manual_cannot_carry_proposal(self):
        self.briefs['events'][1]['beat'] = 'Unreviewed'
        self.assertTrue(any('Manual review must leave beat' in e
                            for e in validate(self.briefs, self.contracts, self.queue)))

    def test_missing_queue_id(self):
        self.queue['jobs'].pop()
        self.assertTrue(any('absent from queue' in e
                            for e in validate(self.briefs, self.contracts, self.queue)))


if __name__ == '__main__':
    unittest.main()
