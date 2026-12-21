#!/usr/bin/env python3
"""Map source-reviewed focus crops and explicit holds from existing studies."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'LOREVERSE_RELEASE_01'


def read(name):
    return json.loads((OUT / name).read_text())


def save(name, value):
    p = OUT / name
    tmp = p.with_suffix(p.suffix + '.tmp')
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
    tmp.replace(p)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('plan', type=Path)
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text())
    index = read('release-index.json')
    index_hash = digest(OUT / 'release-index.json')
    queue = read('visual-production-queue.json')['panels']
    holds = {x['eventId'] for x in read('generation-holds.json')}
    blocked = json.loads((ROOT / 'cinematic/blocked-scenes.json').read_text())
    exceptions = {x['eventId'] for x in json.loads((ROOT / 'cinematic/source_audit_policy.json').read_text())['eventExceptions']}
    art = read('new-artwork.json')
    reservations = read('panel-reservations.json')
    ledger = read('visual-quality-review.json')
    verification = read('visual-coverage-verification.json')
    directions = read('study-direction.json')
    jobs = []
    for job in plan:
        eid = job['eventId']
        event = index['events'][eid]
        study = next(a for a in art if a['eventId'] == eid)
        source = ROOT / study['path']
        assert eid not in holds and eid not in blocked and eid not in exceptions
        assert study['sha256'] == job['sourceSha256'] == digest(source)
        assert study['activePanelIds'] == [eid + '/1']
        assert [p['id'] for p in event['panels']] == [eid + '/1']
        assert not any(r['eventId'] == eid and r['status'] == 'RESERVED' for r in reservations['reservations'])
        for n in (2, 3):
            assert queue[eid + '/' + str(n)]['state'] == 'PREFLIGHT_REQUIRED'
        assert not any(r['eventId'] == eid for r in verification['records'])
        with Image.open(source) as im:
            x, y, w, h = job['crop']
            assert 0 <= x < x+w <= im.width and 0 <= y < y+h <= im.height
        target = OUT / 'artwork' / (eid + '-evidence-focus-r2.png')
        assert not target.exists()
        jobs.append((job, event, study, source, target))
    for job, event, study, source, target in jobs:
        eid = job['eventId']
        for n in (2, 3):
            reservations['reservations'].append(dict(eventId=eid, panelId=eid + '/' + str(n),
                status='RESERVED', reservedAtUtc=now(), releaseSourceRevision=index['sourceRevision'],
                releaseIndexSha256=index_hash, sourceDetail=event['source']['detail'],
                sourceDetailSha256=event['source']['detailSha256'], sourceEvidence=job['sourceEvidence'],
                intendedImage=job['focus'] if n == 2 else 'Hold the focused view.', approval='NONE'))
    save('panel-reservations.json', reservations)
    for job, event, study, source, target in jobs:
        eid = job['eventId']
        with Image.open(source) as im:
            x, y, w, h = job['crop']
            im.crop((x, y, x+w, y+h)).save(target)
            width, height = im.size
        crop_sha = digest(target)
        path = target.relative_to(ROOT).as_posix()
        frames = [dict(id=eid+'/1', path=study['path'], sha256=study['sha256'], crop=[0, 0, width, height])]
        for n in (2, 3):
            frames.append(dict(id=eid+'/'+str(n), path=path, sha256=crop_sha, crop=job['crop'],
                               reusedFromPanel=eid+'/'+str(n-1)))
        study['frames'] = frames
        study['activePanelIds'] = [f['id'] for f in frames]
        study.setdefault('focusCropHistory', []).append(dict(createdAtUtc=now(), sourcePath=study['path'],
            sourceSha256=study['sha256'], outputPath=path, outputSha256=crop_sha, crop=job['crop'],
            method='PIL crop', reason=job['focus'], sourceEvidence=job['sourceEvidence']))
        for r in reservations['reservations']:
            if r['eventId'] == eid and r['status'] == 'RESERVED':
                r.update(status='MAPPED_PROVISIONAL', imagePath=path, imageSha256=crop_sha,
                         reusedFromPanel=eid+('/1' if r['panelId'].endswith('/2') else '/2'))
        row = next(r for r in ledger['records'] if r['eventId'] == eid and r['decision'] == 'PROVISIONAL_VISUAL_MATCH')
        row['activePanelIds'] = study['activePanelIds']
        row['panelReviews'] = [dict(panelId=eid+'/1', scope=job['establish']),
                               dict(panelId=eid+'/2', scope=job['focus'], sha256=study['sha256']),
                               dict(panelId=eid+'/3', scope='Explicit hold on the focused view.', sha256=study['sha256'])]
        verification['records'].append(dict(eventId=eid, sourceDetailSha256=event['source']['detailSha256'],
            sourceEvidence=job['sourceEvidence'], reviewedAtUtc=now(), reviewer='Codex visual inspection',
            scope='Local interpretive visual review. Faces and exact staging remain unverified. Rights unverified.',
            continuity='The focused crop derives from the same source image. The final panel holds that crop.',
            approval='NONE', rights='UNVERIFIED', panels=[
                dict(panelId=f['id'], imageSha256=study['sha256'], renderedSha256=f['sha256'],
                     observation=o, decision='VERIFIED_VISUAL_INTERPRETIVE')
                for f, o in zip(frames, [job['establish'], job['focus'], 'Hold the preceding focused view.'])]))
    for name, obj in [('new-artwork.json', art), ('panel-reservations.json', reservations),
                      ('visual-quality-review.json', ledger), ('visual-coverage-verification.json', verification),
                      ('study-direction.json', directions)]:
        save(name, obj)


if __name__ == '__main__':
    main()
