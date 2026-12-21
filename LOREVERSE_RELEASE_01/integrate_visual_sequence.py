#!/usr/bin/env python3
"""Integrate a visually inspected, reserved two-view sequence and optional explicit hold."""
from pathlib import Path
from PIL import Image
import argparse
import datetime
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'LOREVERSE_RELEASE_01'


def read(name):
    return json.loads((OUT / name).read_text())


def write(name, obj):
    path = OUT / name
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n')
    tmp.replace(path)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('spec', type=Path)
    spec = json.loads(parser.parse_args().spec.read_text())
    eid = spec['eventId']
    index = read('release-index.json')
    event = index['events'][eid]
    reservations = read('panel-reservations.json')
    ids = [eid + '/' + str(n) for n in (1, 2, 3)]
    reserved = [r for r in reservations['reservations'] if r['panelId'] in ids and r['status'] == 'RESERVED']
    assert len(reserved) == 3 and all(r['releaseIndexSha256'] == sha(OUT / 'release-index.json') for r in reserved)
    assert not event['artwork'] and not event['panels']
    assert eid not in {h['eventId'] for h in read('generation-holds.json')}
    assert eid not in json.loads((ROOT / 'cinematic/blocked-scenes.json').read_text())
    art, shots = read('new-artwork.json'), read('shot-studies.json')
    assert eid not in {a['eventId'] for a in art}
    assert not any(s['slotId'] in ids for s in shots)
    paths = []
    for item in spec['images']:
        target = OUT / 'artwork' / (eid + '-' + item['name'] + '-r1.png')
        assert not target.exists()
        with Image.open(item['file']) as im:
            im.verify()
        paths.append(target)
    assert len(paths) == 2
    for item, target in zip(spec['images'], paths):
        shutil.copy2(item['file'], target)
    wide, close = paths
    w, h = Image.open(wide).size
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    source = json.loads((ROOT / 'data/R15_scene_contracts.json').read_text())[eid]['source']
    review = {'observation': spec['wideObservation'], 'limits': spec['limitations'],
              'decision': 'HOLD_SOURCE_FIDELITY_REVIEW'}
    art.append(dict(eventId=eid, path=str(wide.relative_to(ROOT)), sha256=sha(wide),
                    origin='AI_GENERATED_PROVISIONAL_STUDY', tool='OpenAI image_gen built-in',
                    createdAtUtc=now, sourceDetail=event['source']['detail'],
                    sourcePolicy=source['visible_set_policy'], sourceEvidence=[reserved[0]['sourceEvidence']],
                    reviewAfterLegacySkip=dict(legacyScope='BOUNDED_REVIEW_SKIPPED',
                        evidence=spec['skipReview'] + ' ' + spec['legacyDecision']),
                    prompt=spec['images'][0]['prompt'], visualReview=review, approval='NONE',
                    rights='UNVERIFIED', previewMode='PRODUCTION_ONLY', activePanelIds=ids,
                    frames=[dict(id=i, path=str(wide.relative_to(ROOT)), sha256=sha(wide), crop=[0, 0, w, h]) for i in ids]))
    cue = dict(status='PROPOSED_REVIEW_REQUIRED', framing=spec['closeFraming'],
               transition='Cut from the establishing view to the result detail.', sound='Quiet room tone, proposed only.',
               durationSeconds=4, advance='VISITOR_ACTION', reducedMotion='Instant cut on request.')
    audio = 'docs/preproduction/cinematic-audio/arrival.wav'
    cue['musicProposal'] = dict(status='UNAPPROVED_STUDY', default='SILENT', asset=audio,
                                sha256=sha(ROOT / audio), note='Optional original motif for private review.')
    shot = dict(eventId=eid, slotId=ids[1], path=str(close.relative_to(ROOT)), sha256=sha(close),
                sourceImageSha256=sha(wide), sourceDetail=event['source']['detail'],
                origin='AI_GENERATED_PROVISIONAL_STUDY', tool='OpenAI image_gen built-in', createdAtUtc=now,
                prompt=spec['images'][1]['prompt'], visualReview=dict(observation=spec['closeObservation'],
                    limits=spec['limitations'], decision='HOLD_SOURCE_FIDELITY_REVIEW'),
                shotCue=cue, approval='NONE', rights='UNVERIFIED', previewMode='PRODUCTION_ONLY')
    shots.extend([shot, {**shot, 'slotId': ids[2], 'reusedFromPanel': ids[1],
                        'shotCue': {**cue, 'transition': 'Hold the preceding evidence view until the visitor continues.'}}])
    direction = read('study-direction.json')
    direction[eid] = dict(establish=spec['wideObservation'], focus=spec['closeFraming'],
                          reveal='Hold the result in the preceding view.', exit='Explicit Next or Back.',
                          ambience='Optional quiet room tone, unapproved.', sound='Silent by default.')
    for r in reserved:
        target = wide if r['panelId'] == ids[0] else close
        r.update(status='MAPPED_PROVISIONAL', imagePath=str(target.relative_to(ROOT)), imageSha256=sha(target))
        if r['panelId'] == ids[2]:
            r['reusedFromPanel'] = ids[1]
    ledger = read('visual-quality-review.json')
    ledger['records'].append(dict(eventId=eid, sourceDetail=event['source']['detail'],
        image=str(wide.relative_to(ROOT)), sha256=sha(wide), decision='PROVISIONAL_VISUAL_MATCH',
        observation=spec['wideObservation'], limitations=spec['limitations'], activePanelIds=ids,
        panelReviews=[dict(panelId=ids[0], scope=spec['wideObservation']),
                      dict(panelId=ids[1], sha256=sha(close), scope=spec['closeObservation']),
                      dict(panelId=ids[2], sha256=sha(close), scope='Explicit hold on the preceding result.')],
        beatAssessment=dict(status='PROVISIONAL_VISIBLE_ACTION_OR_CONSEQUENCE', reason=spec['closeObservation']),
        reviewer='Codex visual inspection, production-only', approval='NONE'))
    for name, obj in [('new-artwork.json', art), ('shot-studies.json', shots), ('study-direction.json', direction),
                      ('panel-reservations.json', reservations), ('visual-quality-review.json', ledger)]:
        write(name, obj)


if __name__ == '__main__':
    main()
