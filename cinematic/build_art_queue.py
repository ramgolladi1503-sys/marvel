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


def build(base=BASE, root=ROOT):
    raw = (base / 'CINEMATIC_INDEX.json').read_bytes()
    events = json.loads(raw)['events']
    art = json.loads((base / 'CINEMATIC_ART_MAP.json').read_text())['events']
    blocked = json.loads((root / 'cinematic/blocked-scenes.json').read_text())
    jobs = []
    for eid, event in events.items():
        if event['id'] != eid:
            raise ValueError('Source ID mismatch')
        if art.get(eid):
            continue
        jobs.append({'eventId': eid, 'unit': event['unit'], 'title': event['title'],
                     'sourcePage': event['sourcePage'], 'sourceUrl': event['sourceUrl'],
                     'detail': event['detail'], 'location': event['location'],
                     'status': 'MANUAL_REVIEW' if eid in blocked else 'DIRECTION_REQUIRED',
                     'blockReason': blocked.get(eid)})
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
    print(f"{len(data['jobs'])} unillustrated events")
    if args.next:
        print(json.dumps(data['jobs'][:args.next], ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
