#!/usr/bin/env python3
"""Validate event anchor evidence, source links and the mutually exclusive queue."""
import collections
import hashlib
import json
from pathlib import Path
from r16_policy import (INDIVIDUAL_PREFLIGHT, SOURCE_CLARIFICATION,
                        classification, validate_policy)

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent


def read(name):
    return json.loads((OUT / name).read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    release = read('release-index.json')
    anchors = read('event-anchor-index.json')
    queue = read('event-anchor-queue.json')
    reviews = {r['eventId']: r for r in read('visual-coverage-verification.json')['records']}
    holds = {r['eventId'] for r in read('generation-holds.json')}
    contracts = json.loads((ROOT / 'data/R15_scene_contracts.json').read_text())
    r16 = json.loads((ROOT / 'data/R16_scene_contracts.json').read_text())
    blocked = json.loads((ROOT / 'cinematic/blocked-scenes.json').read_text())
    art_policy = json.loads((ROOT / 'cinematic/art_policy.json').read_text())
    validate_policy(r16, contracts, sha(ROOT / 'data/R15_scene_contracts.json'),
                    provider_holds=set(blocked) | holds, flag_policy=art_policy)
    assert anchors['indexSha256'] == queue['indexSha256'] == sha(OUT / 'release-index.json')
    events = release['events']
    assert len(events) == len(queue['events']) == queue['totalEvents'] == 2139
    states = {r['eventId']: r['state'] for r in queue['events']}
    assert set(states) == set(events)
    assert dict(collections.Counter(states.values())) == queue['counts']
    # Two events acquired hard provider SAFETY_NO_RETRY holds during R16 preflight.
    # Locally verified R16 anchors leave the open preflight queue.
    r16_open = set(r16['events']) - {
        eid for eid, row in anchors['events'].items()
        if row.get('decision') == 'ANCHOR_VERIFIED_INTERPRETIVE'
    }
    assert 'w1-3' not in r16['events']
    assert states['w1-3'] == 'GENERATION_HOLD'
    assert queue['counts'].get(INDIVIDUAL_PREFLIGHT) == len(r16_open)
    assert states['w33-s3'] == SOURCE_CLARIFICATION
    for eid in r16['events']:
        assert states[eid] in ('ANCHORED', INDIVIDUAL_PREFLIGHT)
        row = next(r for r in queue['events'] if r['eventId'] == eid)
        assert row.get('generationAuthorized') is False
    for eid in (set(blocked) | holds) & set(r16['events']):
        assert states[eid] in ('GENERATION_HOLD', 'GENERATION_OR_EDITORIAL_HOLD')
    verified = {k: a for k, a in anchors['events'].items() if a['decision'] == 'ANCHOR_VERIFIED_INTERPRETIVE'}
    assert len(verified) == anchors['anchoredEvents'] == queue['counts']['ANCHORED']
    for eid, anchor in verified.items():
        assert eid not in holds and states[eid] == 'ANCHORED'
        event = events[eid]
        assert anchor['sourceDetailSha256'] == event['source']['detailSha256'] == reviews[eid]['sourceDetailSha256']
        assert anchor['approval'] == 'NONE' and anchor['rights'] == 'UNVERIFIED'
        panel = next(p for p in event['panels'] if p['id'] == anchor['panelId'])
        review = next(p for p in reviews[eid]['panels'] if p['panelId'] == anchor['panelId'])
        assert review['decision'] == 'VERIFIED_VISUAL_INTERPRETIVE'
        assert sha(ROOT / panel['image']) == panel['sha256'] == review['imageSha256']
        assert sha(ROOT / anchor['image']) == anchor['imageSha256'] == review['renderedSha256']
    assert len({a['imageSha256'] for a in verified.values()}) == anchors['distinctAnchorImages']
    print(json.dumps({'status': 'PASS_VERIFIED', 'events': len(events), 'anchors': len(verified),
                      'distinctAnchorImages': anchors['distinctAnchorImages'], 'states': queue['counts'],
                      'approval': 'NONE', 'rights': 'UNVERIFIED'}, indent=2))


if __name__ == '__main__':
    main()
