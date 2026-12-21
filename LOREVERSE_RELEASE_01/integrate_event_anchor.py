#!/usr/bin/env python3
"""Integrate a single visually inspected event anchor without inventing additional beats."""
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
    pid = eid + '/1'
    index = read('release-index.json')
    event = index['events'][eid]
    queue = read('visual-production-queue.json')['panels']
    reservations = read('panel-reservations.json')
    reserved = [r for r in reservations['reservations'] if r['panelId'] == pid and r['status'] == 'RESERVED']
    assert len(reserved) == 1 and reserved[0]['releaseIndexSha256'] == sha(OUT / 'release-index.json')
    assert not event['panels'] and not event['artwork']
    assert eid not in {r['eventId'] for r in read('generation-holds.json')}
    assert eid not in json.loads((ROOT / 'cinematic/blocked-scenes.json').read_text())
    assert eid not in {r['eventId'] for r in json.loads((ROOT / 'cinematic/source_audit_policy.json').read_text())['eventExceptions']}
    contract = json.loads((ROOT / 'data/R15_scene_contracts.json').read_text())[eid]['source']
    # R16 permits source-compatible interpretive staging after an explicit
    # per-event preflight. Preserve the legacy R15 slate text as history.
    if queue[pid]['state'] == 'INDIVIDUAL_PREFLIGHT_REQUIRED':
        preflight = spec.get('preflight')
        assert preflight and preflight.get('status') == 'PASS_FOR_PROVISIONAL_INTERPRETIVE_ART'
        r16 = json.loads((ROOT / 'data/R16_scene_contracts.json').read_text())
        assert r16['events'][eid]['classification'] == 'INDIVIDUAL_PREFLIGHT_REQUIRED'
        assert r16['events'][eid]['centralBeatSha256'] == event['source']['detailSha256']
        assert preflight['sourceDetailSha256'] == event['source']['detailSha256']
        assert preflight['visualPolicyVersion'] == 'R16'
    else:
        assert queue[pid]['state'] == 'PREFLIGHT_REQUIRED'
        assert not contract['visible_set_policy'].lower().startswith('neutral production slate only')
    art = read('new-artwork.json')
    assert not any(a['eventId'] == eid for a in art)
    if spec.get('existingCandidateReview'):
        review_ref = spec['existingCandidateReview']
        review_path = ROOT / review_ref['path']
        review_doc = json.loads(review_path.read_text())
        records = review_doc if isinstance(review_doc, list) else review_doc.get('records', [])
        review_row = next((r for r in records if r.get('eventId') == eid
                           and r.get('image') == review_ref['imagePath']), None)
        assert review_row and review_row.get('decision') in ('NOT_ANCHOR', 'HOLD_VISUAL_MISMATCH')
        assert review_row.get('visuallyInspected') is True
        assert review_row.get('sha256') == review_ref['imageSha256']
    if spec.get('legacyReview'):
        legacy = json.loads((ROOT / spec['legacyReview']).read_text())
        assert (any((r if isinstance(r, str) else r['eventId']) == eid for r in legacy.get('skipped', []))
                or any(r['eventId'] == eid and r.get('visuallyInspected') is False and r.get('decision') == 'NEEDS_REVIEW'
                       for r in legacy.get('records', [])))
    elif not spec.get('existingCandidateReview'):
        assert spec.get('noLegacyEvidence') and not event['artwork']
    source = Path(spec['generatedFile'])
    existing_provenance = None
    if spec.get('existingProvenance'):
        provenance_path = ROOT / spec['existingProvenance']
        rows = json.loads(provenance_path.read_text())
        if isinstance(rows, dict):
            source_key = source.relative_to(ROOT).as_posix()
            recorded_hash = rows.get(source_key)
        else:
            row = next(r for r in rows if r.get('eventId') == eid and r.get('file') == source.name)
            recorded_hash = row.get('sha256')
        if recorded_hash:
            assert sha(source) == recorded_hash
        existing_provenance = dict(path=spec['existingProvenance'], sha256=sha(provenance_path),
                                   sourceImageSha256=sha(source), recordedImageHash=recorded_hash)
    target = OUT / 'artwork' / (eid + '-' + spec['name'] + '-r1.png')
    assert not target.exists()
    with Image.open(source) as im:
        im.verify()
    with Image.open(source) as im:
        width, height = im.size
    shutil.copy2(source, target)
    digest = sha(target)
    path = target.relative_to(ROOT).as_posix()
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    evidence = reserved[0]['sourceEvidence']
    frame = dict(id=pid, path=path, sha256=digest, crop=[0, 0, width, height])
    art.append(dict(eventId=eid, path=path, sha256=digest, origin=('EXISTING_PROVISIONAL_STUDY' if existing_provenance else 'AI_GENERATED_PROVISIONAL_STUDY'),
        tool=('See original provenance' if existing_provenance else 'OpenAI image_gen built-in'), existingProvenance=existing_provenance, createdAtUtc=now, sourceDetail=event['source']['detail'],
        sourcePolicy=contract['visible_set_policy'], sourceEvidence=[evidence],
        visualPolicyVersion='R16', visualStatus='PROVISIONAL_INTERPRETIVE_ART',
        interpretiveDetails=['Platform and environment geometry', 'Lighting and atmosphere',
                             'Camera position and framing', 'Character appearance and positioning',
                             'Diorama composition'],
        **({'reviewAfterLegacySkip': dict(legacyScope='BOUNDED_REVIEW_SKIPPED',
            evidence=spec['legacyReview'] + ' Legacy candidate deferred. New study inspected separately; legacy remains held.')}
           if spec.get('legacyReview') else {}),
        **({'existingCandidateReview': spec['existingCandidateReview']}
           if spec.get('existingCandidateReview') else {}),
        prompt=spec['prompt'], visualReview=dict(observation=spec['observation'], limits=spec['limits'],
        decision='ACCEPT_PROVISIONAL_ANCHOR', visuallyInspected=True, reviewedAtUtc=now),
        approval='NONE', rights='UNVERIFIED',
        previewMode='PRODUCTION_ONLY', activePanelIds=[pid], frames=[frame]))
    reserved[0].update(status='MAPPED_PROVISIONAL', imagePath=path, imageSha256=digest)
    verification = read('visual-coverage-verification.json')
    verification['records'].append(dict(eventId=eid, sourceDetailSha256=event['source']['detailSha256'],
        sourceEvidence=evidence, reviewedAtUtc=now, reviewer='Codex visual inspection',
        scope='Local interpretive visual review. ' + spec['limits'], continuity='Single establishing anchor; later panels remain unfilled.',
        approval='NONE', rights='UNVERIFIED', panels=[dict(panelId=pid, imageSha256=digest,
        renderedSha256=digest, observation=spec['observation'], decision='VERIFIED_VISUAL_INTERPRETIVE')]))
    ledger = read('visual-quality-review.json')
    ledger['records'].append(dict(eventId=eid, sourceDetail=event['source']['detail'], image=path, sha256=digest,
        decision='PROVISIONAL_VISUAL_MATCH', observation=spec['observation'], limitations=spec['limits'],
        activePanelIds=[pid], panelReviews=[dict(panelId=pid, sha256=digest, scope=spec['observation'])],
        reviewer='Codex visual inspection, production-only', approval='NONE'))
    direction = read('study-direction.json')
    direction[eid] = dict(establish=spec['observation'], focus='Later distinct beats remain unbuilt.',
                          reveal='Wait for explicit visitor action.', exit='Explicit Next or Back.',
                          ambience='Silent by default.', sound='Silent by default.')
    for name, obj in [('new-artwork.json', art), ('panel-reservations.json', reservations),
                      ('visual-coverage-verification.json', verification), ('visual-quality-review.json', ledger),
                      ('study-direction.json', direction)]:
        save(name, obj)
    print('Integrated anchor', pid, digest)


if __name__ == '__main__':
    main()
