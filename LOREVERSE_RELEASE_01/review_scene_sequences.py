#!/usr/bin/env python3
"""Seal an explicitly inspected sequence of existing rendered panels."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent


def read(name):
    return json.loads((OUT / name).read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('plan', type=Path)
    plan = json.loads(parser.parse_args().plan.read_text())
    index = read('release-index.json')
    verification = read('visual-coverage-verification.json')
    holds = {x['eventId'] for x in read('generation-holds.json')}
    exceptions = {x['eventId'] for x in json.loads(
        (ROOT / 'cinematic/source_audit_policy.json').read_text())['eventExceptions']}
    blocked = json.loads((ROOT / 'cinematic/blocked-scenes.json').read_text())
    existing = {r['eventId'] for r in verification['records']}
    additions = []
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    for job in plan:
        eid = job['eventId']
        assert eid not in existing and eid not in holds and eid not in exceptions and eid not in blocked
        event = index['events'][eid]
        assert len(event['panels']) == len(job['observations'])
        panels = []
        for p, observation in zip(event['panels'], job['observations']):
            if observation is None:
                continue
            assert p['id'].startswith(eid + '/') and observation
            assert sha(ROOT / p['image']) == p['sha256']
            rendered = p.get('renderedPanel') or p['image']
            rh = p.get('renderedSha256') or p['sha256']
            assert sha(ROOT / rendered) == rh
            panels.append(dict(panelId=p['id'], imageSha256=p['sha256'], renderedSha256=rh,
                               observation=observation, decision='VERIFIED_VISUAL_INTERPRETIVE'))
        additions.append(dict(eventId=eid, sourceDetailSha256=event['source']['detailSha256'],
            sourceEvidence=event['source']['url'], reviewedAtUtc=now, reviewer='Codex visual inspection',
            scope='Local interpretive visual review of the existing rendered sequence. Rights and likeness unverified.',
            continuity=job['continuity'], approval='NONE', rights='UNVERIFIED', panels=panels))
        existing.add(eid)
    verification['records'].extend(additions)
    path = OUT / 'visual-coverage-verification.json'
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(verification, indent=2, ensure_ascii=False) + '\n')
    tmp.replace(path)
    print('Reviewed', sum(len(r['panels']) for r in additions), 'existing panels')


if __name__ == '__main__':
    main()
