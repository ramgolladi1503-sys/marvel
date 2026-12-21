#!/usr/bin/env python3
"""Record explicit visual reviews of existing, inspected focus and hold renders."""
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
    rows = {r['eventId']: r for r in verification['records']}
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    pending = []
    for job in plan:
        eid = job['eventId']
        event = index['events'][eid]
        row = rows[eid]
        assert row['sourceDetailSha256'] == event['source']['detailSha256']
        panels = {p['id']: p for p in event['panels']}
        already = {p['panelId'] for p in row['panels']}
        for n in job['panels']:
            pid = eid + '/' + str(n)
            assert n in (2, 3) and pid not in already
            p = panels[pid]
            # These are inspected crops of the same source moment, never separate actions.
            assert not p.get('independentShot') and p['sha256'] == panels[eid+'/1']['sha256']
            assert sha(ROOT / p['image']) == p['sha256']
            rendered = p.get('renderedPanel') or p['image']
            rendered_sha = p.get('renderedSha256') or p['sha256']
            assert sha(ROOT / rendered) == rendered_sha
            observation = job['focus'] if n == 2 else 'Hold the same source moment in the inspected closer framing. ' + job['focus']
            pending.append((row, dict(panelId=pid, imageSha256=p['sha256'],
                                      renderedSha256=rendered_sha, observation=observation,
                                      decision='VERIFIED_VISUAL_INTERPRETIVE')))
    for row, panel in pending:
        row['panels'].append(panel)
        row.setdefault('panelReviewHistory', []).append(dict(
            panelId=panel['panelId'], reviewedAtUtc=now, reviewer='Codex visual inspection',
            evidence='Rendered panel inspected in sequence-review sheets; source moment retained.',
            approval='NONE', rights='UNVERIFIED'))
    path = OUT / 'visual-coverage-verification.json'
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(verification, indent=2, ensure_ascii=False) + '\n')
    tmp.replace(path)
    print('Reviewed', len(pending), 'existing focus/hold panels')


if __name__ == '__main__':
    main()
