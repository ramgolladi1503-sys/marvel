#!/usr/bin/env python3
"""Export the unresolved restricted slots with their existing evidence and reasons."""
import collections
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent


def read(path):
    return json.loads(path.read_text())


def main():
    index_path = OUT / 'release-index.json'
    index = read(index_path)
    queue = read(OUT / 'visual-production-queue.json')['panels']
    holds = {r['eventId']: r for r in read(OUT / 'generation-holds.json')}
    exceptions = {r['eventId']: r for r in read(ROOT / 'cinematic/source_audit_policy.json')['eventExceptions']}
    blocked = read(ROOT / 'cinematic/blocked-scenes.json')
    rows = {}
    for pid, q in queue.items():
        if q['state'] not in ('SOURCE_POLICY_HOLD', 'GENERATION_OR_EDITORIAL_HOLD'):
            continue
        eid = q['eventId']
        event = index['events'][eid]
        assert q['sourceDetailSha256'] == event['source']['detailSha256']
        reasons = []
        if eid in exceptions:
            reasons.append(exceptions[eid]['reason'])
        if eid in holds:
            reasons.append(holds[eid]['reason'])
        if eid in blocked:
            reasons.append(blocked[eid])
        reasons.extend(b['evidence'] for b in event['blockers'] if b.get('evidence'))
        if q.get('sourcePolicy'):
            reasons.append(q['sourcePolicy'])
        if q.get('generationHold'):
            reasons.append(q['generationHold'])
        rows[pid] = dict(eventId=eid, state=q['state'], sourceDetailSha256=q['sourceDetailSha256'],
                         sourceUrl=q['sourceUrl'], codes=q['blockerCodes'],
                         evidence=list(dict.fromkeys(r if isinstance(r, str) else json.dumps(r, ensure_ascii=False, sort_keys=True) for r in reasons)))
    result = dict(indexSha256=hashlib.sha256(index_path.read_bytes()).hexdigest(),
                  counts=dict(collections.Counter(r['state'] for r in rows.values())),
                  policy='Restricted slots are not visually complete. Preserve holds until the recorded dependency is resolved.',
                  panels=rows)
    dest = OUT / 'panel-dependencies.json'
    temp = dest.with_suffix('.tmp')
    temp.write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':'))+'\n')
    temp.replace(dest)
    print(result['counts'])


if __name__ == '__main__':
    main()
