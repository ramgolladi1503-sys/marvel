#!/usr/bin/env python3
"""Map visually inspected focus crops and explicit holds onto empty slots only."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
from PIL import Image

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent


def read(name):
    return json.loads((OUT / name).read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, value):
    path = OUT / name
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
    tmp.replace(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('plan', type=Path)
    plan = json.loads(parser.parse_args().plan.read_text())
    index = read('release-index.json')
    index_hash = sha(OUT / 'release-index.json')
    queue = read('visual-production-queue.json')['panels']
    holds = {r['eventId'] for r in read('generation-holds.json')}
    blocked = json.loads((ROOT / 'cinematic/blocked-scenes.json').read_text())
    exceptions = {r['eventId'] for r in json.loads(
        (ROOT / 'cinematic/source_audit_policy.json').read_text())['eventExceptions']}
    story = {r['event_id']: r for r in json.loads((ROOT / 'data/R8_storyboards.json').read_text())}
    artwork = read('new-artwork.json')
    reservations = read('panel-reservations.json')
    verification = read('visual-coverage-verification.json')
    ledger = read('visual-quality-review.json')
    jobs = []
    assert len(plan) <= 12 and len({j['eventId'] for j in plan}) == len(plan)
    for job in plan:
        eid = job['eventId']
        event = index['events'][eid]
        study = next(a for a in artwork if a['eventId'] == eid)
        review = next(r for r in verification['records'] if r['eventId'] == eid)
        row = next(r for r in ledger['records'] if r['eventId'] == eid)
        assert eid not in holds and eid not in blocked and eid not in exceptions
        assert study['activePanelIds'] == [eid + '/1']
        assert [p['id'] for p in event['panels']] == [eid + '/1']
        assert [p['panelId'] for p in review['panels']] == [eid + '/1']
        assert review['sourceDetailSha256'] == event['source']['detailSha256']
        assert study['sha256'] == job['sourceSha256'] == sha(ROOT / study['path'])
        assert not any(r['eventId'] == eid and r['status'] == 'RESERVED'
                       for r in reservations['reservations'])
        for n in (2, 3):
            pid = eid + '/' + str(n)
            assert queue[pid]['state'] == 'PREFLIGHT_REQUIRED'
            assert queue[pid]['caption'] == story[eid]['panels'][n-1]['caption']
        assert story[eid]['panels'][1]['phase'] == 'move'
        assert story[eid]['panels'][2]['phase'] == 'hold'
        target = OUT / 'artwork' / (eid + '-reviewed-focus-r3.png')
        assert not target.exists()
        with Image.open(ROOT / study['path']) as im:
            x, y, w, h = job['crop']
            assert 0 <= x < x+w <= im.width and 0 <= y < y+h <= im.height
            size = im.size
        jobs.append((job, event, study, review, row, target, size))
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    for job, event, study, review, row, target, size in jobs:
        eid = job['eventId']
        for n in (2, 3):
            reservations['reservations'].append(dict(
                eventId=eid, panelId=eid+'/'+str(n), status='RESERVED', reservedAtUtc=now,
                releaseIndexSha256=index_hash, sourceDetail=event['source']['detail'],
                sourceDetailSha256=event['source']['detailSha256'], sourceEvidence=review['sourceEvidence'],
                intendedImage=job['focus'] if n == 2 else 'Hold the focused view.',
                approval='NONE'))
    save('panel-reservations.json', reservations)
    for job, event, study, review, row, target, size in jobs:
        eid = job['eventId']
        with Image.open(ROOT / study['path']) as im:
            x, y, w, h = job['crop']
            im.crop((x, y, x+w, y+h)).save(target)
        digest = sha(target)
        path = target.relative_to(ROOT).as_posix()
        frames = [dict(id=eid+'/1', path=study['path'], sha256=study['sha256'], crop=[0, 0, *size])]
        for n in (2, 3):
            frames.append(dict(id=eid+'/'+str(n), path=path, sha256=digest, crop=job['crop'],
                               reusedFromPanel=eid+'/'+str(n-1)))
        study['frames'] = frames
        study['activePanelIds'] = [f['id'] for f in frames]
        study.setdefault('focusCropHistory', []).append(dict(
            createdAtUtc=now, sourcePath=study['path'], sourceSha256=study['sha256'],
            outputPath=path, outputSha256=digest, crop=job['crop'], method='PIL crop',
            reason=job['focus'], sourceEvidence=review['sourceEvidence']))
        for reservation in reservations['reservations']:
            if reservation['eventId'] == eid and reservation['status'] == 'RESERVED':
                n = int(reservation['panelId'].split('/')[-1])
                reservation.update(status='MAPPED_PROVISIONAL', imagePath=path, imageSha256=digest,
                                   reusedFromPanel=eid+'/'+str(n-1))
        row['activePanelIds'] = study['activePanelIds']
        row['panelReviews'] = [dict(panelId=eid+'/1', sha256=study['sha256'], scope=review['panels'][0]['observation'])]
        for n, observation in ((2, job['focus']), (3, 'Hold the preceding focused view.')):
            review['panels'].append(dict(panelId=eid+'/'+str(n), imageSha256=study['sha256'],
                                         renderedSha256=digest, observation=observation,
                                         decision='VERIFIED_VISUAL_INTERPRETIVE'))
            row['panelReviews'].append(dict(panelId=eid+'/'+str(n), sha256=study['sha256'], scope=observation))
        review['continuity'] = 'Focused crop preserves the source moment; final panel explicitly holds the crop.'
    for name, value in [('new-artwork.json', artwork), ('panel-reservations.json', reservations),
                        ('visual-coverage-verification.json', verification), ('visual-quality-review.json', ledger)]:
        save(name, value)
    print('Mapped', len(jobs)*2, 'previously empty focus/hold panels')


if __name__ == '__main__':
    main()
