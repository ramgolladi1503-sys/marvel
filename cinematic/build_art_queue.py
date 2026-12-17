#!/usr/bin/env python3
"""Create a deterministic local work queue. No generation or approval occurs."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'docs/preproduction'
OUTPUT = BASE / 'CINEMATIC_ART_QUEUE.json'
PRIORITY = ('w39.4-6',)
STYLE = ('Horizontal circular floating cutaway diorama, realistic cinematic miniature, '
         'crisp cyan and gold rim lighting, centered composition, solid #050811 background. '
         'No flags, national symbols, logos or text. Preserve the source setting and era. '
         'No weapons or violent action. Require human source and flag review.')


def authored_briefs(root):
    """Keep briefs addressable and preserve their editorial review holds."""
    directory = root / 'cinematic'
    paths = [directory / 'next_visual_briefs.json']
    paths.extend(sorted(directory.glob('visual_briefs_batch_*.json')))
    briefs = {}
    for path in paths:
        if not path.exists():
            continue
        document = json.loads(path.read_text())
        if not isinstance(document, dict) or not isinstance(document.get('events'), list):
            raise ValueError(f'Invalid brief document: {path.name}')
        for row in document['events']:
            eid = row.get('eventId') if isinstance(row, dict) else None
            if not isinstance(eid, str) or not eid or eid in briefs:
                raise ValueError(f'Invalid or duplicate brief ID: {path.name}')
            status = row.get('status')
            reason = row.get('soundOrReviewReason')
            briefs[eid] = {
                'status': status if isinstance(status, str) else None,
                'reason': reason if isinstance(reason, str) else None,
            }
    return briefs


def source_policies(root):
    """Load source-authoritative visual policies; missing data fails closed."""
    path = root / 'data/R15_scene_contracts.json'
    if not path.is_file():
        raise ValueError('R15 scene contracts are required to build the art queue')
    contracts = json.loads(path.read_text())
    if not isinstance(contracts, dict):
        raise ValueError('Invalid R15 scene contracts')
    policies = {}
    for eid, record in contracts.items():
        source = record.get('source') if isinstance(record, dict) else None
        if not isinstance(source, dict) or source.get('id') != eid:
            raise ValueError(f'Invalid R15 source identity: {eid}')
        policy = source.get('visible_set_policy')
        if not isinstance(policy, str) or not policy.strip():
            raise ValueError(f'Missing R15 visible-set policy: {eid}')
        policies[eid] = policy.strip()
    return policies


def build(base=BASE, root=ROOT):
    raw = (base / 'CINEMATIC_INDEX.json').read_bytes()
    events = json.loads(raw)['events']
    art_map = json.loads((base / 'CINEMATIC_ART_MAP.json').read_text())
    art = art_map['events']
    image_status = {
        row['file']: row.get('status')
        for row in art_map.get('images', [])
        if isinstance(row, dict) and isinstance(row.get('file'), str)
    }
    blocked = json.loads((root / 'cinematic/blocked-scenes.json').read_text())
    rejection_file = root / 'cinematic/generation_rejections.json'
    rejected = set(json.loads(rejection_file.read_text())['eventIds']) if rejection_file.exists() else set()
    if rejected - events.keys():
        raise ValueError('Generation rejection ID absent from source index')
    authored = authored_briefs(root)
    authored_ids = set(authored)
    if authored_ids - events.keys():
        raise ValueError('Brief ID absent from source index')
    policies = source_policies(root)
    jobs = []
    for eid, event in events.items():
        if event['id'] != eid:
            raise ValueError('Source ID mismatch')
        if eid not in policies:
            raise ValueError(f'R15 source policy absent for indexed event: {eid}')
        linked_art = art.get(eid) or []
        # The live map also lists excluded, pending, and unassigned files.
        # Only indexed or source-fidelity-held images count as candidates.
        has_candidate = (any(image_status.get(path) in ('HOLD_SOURCE_FIDELITY_REVIEW', 'INDEXED')
                             for path in linked_art)
                         if image_status else bool(linked_art))
        brief = authored.get(eid, {})
        brief_manual = brief.get('status') == 'MANUAL_REVIEW'
        if has_candidate and eid not in authored_ids:
            continue
        direction_proposed = brief.get('status') == 'DIRECTION_PROPOSAL'
        neutral_slate_only = policies[eid].lower().startswith('neutral production slate only')
        status = ('MANUAL_REVIEW' if eid in blocked or eid in rejected or brief_manual or neutral_slate_only else
                  'CANDIDATE_HELD' if has_candidate else
                  'ART_REQUIRED' if direction_proposed else 'DIRECTION_REQUIRED')
        brief_reason = ('VISUAL_BRIEF_MANUAL_REVIEW: ' + brief['reason']
                        if brief_manual and brief.get('reason') else
                        'VISUAL_BRIEF_MANUAL_REVIEW' if brief_manual else None)
        jobs.append({'eventId': eid, 'unit': event['unit'], 'title': event['title'],
                     'sourcePage': event['sourcePage'], 'sourceUrl': event['sourceUrl'],
                     'detail': event['detail'], 'location': event['location'],
                     'status': status,
                     'blockReason': (blocked.get(eid) or
                         ('IMAGE_GENERATION_SAFETY_REJECTED_NO_RETRY' if eid in rejected else None) or
                         brief_reason or
                         ('R15_NEUTRAL_SLATE_ONLY: ' + policies[eid] if neutral_slate_only else None))})
    priority = {eid: index for index, eid in enumerate(PRIORITY)}
    jobs.sort(key=lambda job: priority.get(job['eventId'], len(priority)))
    return {'version': 1, 'sourceSha256': hashlib.sha256(raw).hexdigest(),
            'style': STYLE, 'note': 'Source descriptions are context only. Author a safe, specific visual concept before generation. No job is approved.',
            'jobs': jobs}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--next', type=int, default=0, help='Print the next N source records')
    args = parser.parse_args()
    if args.next < 0 or args.next > 100:
        parser.error('--next must be between 0 and 100')
    data = build()
    rendered = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text() != rendered:
            raise SystemExit('Art queue missing or stale')
    else:
        OUTPUT.write_text(rendered)
    counts = {status: sum(job['status'] == status for job in data['jobs'])
              for status in ('MANUAL_REVIEW', 'DIRECTION_REQUIRED', 'ART_REQUIRED', 'CANDIDATE_HELD')}
    print('queue status counts:', json.dumps(counts, sort_keys=True))
    if args.next:
        print(json.dumps(data['jobs'][:args.next], ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
