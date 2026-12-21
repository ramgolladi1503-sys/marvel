#!/usr/bin/env python3
"""Maintain a panel preflight queue. Initialize once; refresh only changed events."""
import argparse
import hashlib
import json
from pathlib import Path
from r16_policy import INDIVIDUAL_PREFLIGHT, SOURCE_CLARIFICATION, classification, validate_policy

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'LOREVERSE_RELEASE_01'
QUEUE = OUT / 'visual-production-queue.json'


def read(path):
    return json.loads(path.read_text())


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--initialize', action='store_true')
    group.add_argument('--events', nargs='+')
    args = parser.parse_args()
    if args.initialize and QUEUE.exists():
        parser.error('Queue already exists. Use --events for incremental refresh.')
    if args.events and not QUEUE.exists():
        parser.error('Initialize the queue first.')
    index_path = OUT / 'release-index.json'
    index = read(index_path)
    index_hash = hashlib.sha256(index_path.read_bytes()).hexdigest()
    story = {x['event_id']: x for x in read(ROOT / 'data/R8_storyboards.json')}
    contracts = read(ROOT / 'data/R15_scene_contracts.json')
    r16 = read(ROOT / 'data/R16_scene_contracts.json')
    holds = {x['eventId']: x for x in read(OUT / 'generation-holds.json')}
    blocked = read(ROOT / 'cinematic/blocked-scenes.json')
    exceptions = {x['eventId'] for x in read(ROOT / 'cinematic/source_audit_policy.json')['eventExceptions']}
    validate_policy(r16, contracts, hashlib.sha256((ROOT / 'data/R15_scene_contracts.json').read_bytes()).hexdigest(),
                    provider_holds=set(blocked) | set(holds), flag_policy=read(ROOT / 'cinematic/art_policy.json'))
    queue = {'schemaVersion': 1, 'policy': 'All entries require fresh panel-specific preflight before generation.',
             'panels': {}} if args.initialize else read(QUEUE)
    for eid in (index['events'] if args.initialize else args.events):
        event = index['events'][eid]
        source = event['source']
        codes = sorted(b['code'] for b in event['blockers'])
        active = {p['id'] for p in event['panels']}
        captions = story.get(eid, {}).get('panels', [])
        for n, slot in enumerate(event['panelSlots']):
            pid = slot['id']
            if pid in active:
                queue['panels'].pop(pid, None)
                continue
            if eid in holds or eid in blocked or 'GENERATION_OR_EDITORIAL_BLOCK' in codes:
                state = 'GENERATION_OR_EDITORIAL_HOLD'
            elif classification(eid, r16) == SOURCE_CLARIFICATION or eid in exceptions or 'SOURCE_CLARIFICATION' in codes:
                state = SOURCE_CLARIFICATION
            elif classification(eid, r16) == INDIVIDUAL_PREFLIGHT:
                state = INDIVIDUAL_PREFLIGHT
            elif 'NEUTRAL_SLATE_ONLY' in codes:
                state = 'SOURCE_POLICY_HOLD'
            else:
                state = 'PREFLIGHT_REQUIRED'
            prior = queue['panels'].get(pid, {})
            queue['panels'][pid] = {
                'eventId': eid, 'panelId': pid, 'state': state,
                'sourceDetail': source['detail'], 'sourceDetailSha256': source['detailSha256'],
                'sourceUrl': source['url'], 'contract': source['contract'],
                'sourcePolicy': contracts[eid]['source'].get('visible_set_policy'),
                'visualPolicyVersion': 'R16' if classification(eid, r16) else 'R15',
                'visualStatus': (r16.get('provisionalArtworkStatus')
                                 if classification(eid, r16) == INDIVIDUAL_PREFLIGHT else None),
                'caption': captions[n]['caption'] if n < len(captions) else None,
                'blockerCodes': codes, 'generationHold': holds.get(eid, {}).get('reason'),
                'evaluatedAgainstIndexSha256': index_hash,
                'editorialNotes': prior.get('editorialNotes', []),
                'generationAuthorized': False,
            }
    temp = QUEUE.with_suffix('.tmp')
    temp.write_text(json.dumps(queue, indent=2, ensure_ascii=False) + '\n')
    temp.replace(QUEUE)
    print(f"Queue contains {len(queue['panels'])} empty slots")


if __name__ == '__main__':
    main()
