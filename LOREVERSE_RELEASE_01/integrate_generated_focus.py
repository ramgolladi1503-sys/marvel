#!/usr/bin/env python3
"""Integrate one inspected generated establishing view, focused crop and explicit hold."""
import argparse
import datetime
import hashlib
import json
import shutil
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'LOREVERSE_RELEASE_01'


def read(name):
    return json.loads((OUT / name).read_text())


def save(name, obj):
    dest = OUT / name
    tmp = dest.with_suffix(dest.suffix + '.tmp')
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n')
    tmp.replace(dest)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('spec', type=Path)
    spec = json.loads(parser.parse_args().spec.read_text())
    eid = spec['eventId']
    index = read('release-index.json')
    event = index['events'][eid]
    ids = [eid + '/' + str(n) for n in (1, 2, 3)]
    queue = read('visual-production-queue.json')['panels']
    reservations = read('panel-reservations.json')
    reserved = [r for r in reservations['reservations'] if r['panelId'] in ids and r['status'] == 'RESERVED']
    assert len(reserved) == 3 and all(r['releaseIndexSha256'] == sha(OUT / 'release-index.json') for r in reserved)
    assert not event['panels'] and not event['artwork']
    assert all(queue[i]['state'] == 'PREFLIGHT_REQUIRED' for i in ids)
    assert eid not in {r['eventId'] for r in read('generation-holds.json')}
    assert eid not in json.loads((ROOT / 'cinematic/blocked-scenes.json').read_text())
    policy = json.loads((ROOT / 'cinematic/source_audit_policy.json').read_text())
    assert eid not in {r['eventId'] for r in policy['eventExceptions']}
    contract = json.loads((ROOT / 'data/R15_scene_contracts.json').read_text())[eid]['source']
    assert not contract['visible_set_policy'].lower().startswith('neutral production slate only')
    art = read('new-artwork.json')
    assert not any(a['eventId'] == eid for a in art)
    legacy = json.loads((ROOT / spec['legacyReview']).read_text())
    assert (any((r if isinstance(r, str) else r['eventId']) == eid for r in legacy.get('skipped', []))
            or any(r['eventId'] == eid and r.get('visuallyInspected') is False and r.get('decision') == 'NEEDS_REVIEW'
                   for r in legacy.get('records', [])))
    source = Path(spec['generatedFile'])
    wide = OUT / 'artwork' / (eid + '-' + spec['name'] + '-r1.png')
    focus = OUT / 'artwork' / (eid + '-focus-r1.png')
    assert not wide.exists() and not focus.exists()
    with Image.open(source) as im:
        w, h = im.size
        x, y, cw, ch = spec['crop']
        assert 0 <= x < x+cw <= w and 0 <= y < y+ch <= h
        crop = im.crop((x, y, x+cw, y+ch))
        crop.save(focus)
    shutil.copy2(source, wide)
    wh, fh = sha(wide), sha(focus)
    rel = lambda p: p.relative_to(ROOT).as_posix()
    frames = [dict(id=ids[0], path=rel(wide), sha256=wh, crop=[0, 0, w, h])]
    frames.extend(dict(id=ids[n], path=rel(focus), sha256=fh, crop=spec['crop'], reusedFromPanel=ids[n-1]) for n in (1, 2))
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    evidence = reserved[0]['sourceEvidence']
    art.append(dict(eventId=eid, path=rel(wide), sha256=wh, origin='AI_GENERATED_PROVISIONAL_STUDY',
        tool='OpenAI image_gen built-in', createdAtUtc=now, sourceDetail=event['source']['detail'],
        sourcePolicy=contract['visible_set_policy'], sourceEvidence=[evidence],
        reviewAfterLegacySkip=dict(legacyScope='BOUNDED_REVIEW_SKIPPED',
            evidence=spec['legacyReview'] + ' Legacy candidate deferred. New study inspected separately; legacy remains held.'),
        prompt=spec['prompt'], visualReview=dict(observation=spec['establish'], limits=spec['limits'],
        decision='HOLD_SOURCE_FIDELITY_REVIEW'), approval='NONE', rights='UNVERIFIED',
        previewMode='PRODUCTION_ONLY', activePanelIds=ids, frames=frames))
    for r in reserved:
        frame = frames[ids.index(r['panelId'])]
        r.update(status='MAPPED_PROVISIONAL', imagePath=frame['path'], imageSha256=frame['sha256'])
        if frame.get('reusedFromPanel'):
            r['reusedFromPanel'] = frame['reusedFromPanel']
    verification = read('visual-coverage-verification.json')
    verification['records'].append(dict(eventId=eid, sourceDetailSha256=event['source']['detailSha256'],
        sourceEvidence=evidence, reviewedAtUtc=now, reviewer='Codex visual inspection',
        scope='Local interpretive visual review. ' + spec['limits'], continuity='Focus and hold derive from the same image.',
        approval='NONE', rights='UNVERIFIED', panels=[
            dict(panelId=f['id'], imageSha256=wh, renderedSha256=f['sha256'], observation=o,
                 decision='VERIFIED_VISUAL_INTERPRETIVE')
            for f, o in zip(frames, [spec['establish'], spec['focus'], 'Hold the preceding focused view.'])]))
    ledger = read('visual-quality-review.json')
    ledger['records'].append(dict(eventId=eid, sourceDetail=event['source']['detail'], image=rel(wide),
        sha256=wh, decision='PROVISIONAL_VISUAL_MATCH', observation=spec['establish'],
        limitations=spec['limits'], activePanelIds=ids,
        panelReviews=[dict(panelId=f['id'], sha256=f['sha256'], scope=o) for f, o in
                      zip(frames, [spec['establish'], spec['focus'], 'Hold the focused view.'])],
        reviewer='Codex visual inspection, production-only', approval='NONE'))
    direction = read('study-direction.json')
    direction[eid] = dict(establish=spec['establish'], focus=spec['focus'], reveal='Hold the focused view.',
                          exit='Explicit Next or Back.', ambience='Silent by default.', sound='Silent by default.')
    for name, obj in [('new-artwork.json', art), ('panel-reservations.json', reservations),
                      ('visual-coverage-verification.json', verification), ('visual-quality-review.json', ledger),
                      ('study-direction.json', direction)]:
        save(name, obj)
    print('Integrated', eid, wh)


if __name__ == '__main__':
    main()
