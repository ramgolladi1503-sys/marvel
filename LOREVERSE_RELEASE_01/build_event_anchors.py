#!/usr/bin/env python3
"""Build a source- and image-hash checked event-first queue from explicit visual decisions."""
import collections
import hashlib
import json
from pathlib import Path
from r16_policy import INDIVIDUAL_PREFLIGHT, SOURCE_CLARIFICATION, classification

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent


def read(name):
    return json.loads((OUT / name).read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(name, value):
    dest = OUT / name
    tmp = dest.with_suffix(dest.suffix + '.tmp')
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
    tmp.replace(dest)


def main():
    index = read('release-index.json')
    r16 = json.loads((ROOT / 'data/R16_scene_contracts.json').read_text())
    queue = read('visual-production-queue.json')['panels']
    reviews = {r['eventId']: r for r in read('visual-coverage-verification.json')['records']}
    decisions = read('event-anchor-decisions.json')
    holds = {r['eventId']: r for r in read('generation-holds.json')}
    results, work = {}, []
    for eid, decision in decisions.items():
        event = index['events'][eid]
        pid = decision.get('panelId')
        result = dict(decision=decision['decision'], reason=decision['reason'], panelId=pid,
                      sourceDetail=event['source']['detail'],
                      sourceDetailSha256=event['source']['detailSha256'])
        if decision['decision'] == 'ANCHOR_VERIFIED_INTERPRETIVE':
            assert eid in reviews and reviews[eid]['sourceDetailSha256'] == result['sourceDetailSha256']
            review = next(p for p in reviews[eid]['panels'] if p['panelId'] == pid)
            panel = next(p for p in event['panels'] if p['id'] == pid)
            assert review['decision'] == 'VERIFIED_VISUAL_INTERPRETIVE'
            assert panel['sha256'] == review['imageSha256']
            assert (panel.get('renderedSha256') or panel['sha256']) == review['renderedSha256']
            image = panel.get('renderedPanel') or panel['image']
            assert sha(ROOT / image) == review['renderedSha256']
            assert eid not in holds
            result.update(image=image, imageSha256=review['renderedSha256'],
                          sourceImageSha256=panel['sha256'], sourceEvidence=reviews[eid]['sourceEvidence'],
                          observation=review['observation'], approval='NONE', rights='UNVERIFIED')
        results[eid] = result
    for eid, event in index['events'].items():
        decision = results.get(eid, {})
        if decision.get('decision') == 'ANCHOR_VERIFIED_INTERPRETIVE':
            state = 'ANCHORED'
        elif eid in holds:
            state = 'GENERATION_HOLD'
        elif classification(eid, r16) == SOURCE_CLARIFICATION:
            state = 'SOURCE_CLARIFICATION_HOLD'
        elif classification(eid, r16) == INDIVIDUAL_PREFLIGHT:
            state = INDIVIDUAL_PREFLIGHT
        else:
            slots = [queue.get(p['id'], {}) for p in event['panelSlots']]
            states = {s.get('state') for s in slots}
            if 'SOURCE_CLARIFICATION_HOLD' in states:
                state = 'SOURCE_CLARIFICATION_HOLD'
            elif 'SOURCE_POLICY_HOLD' in states:
                state = 'SOURCE_POLICY_HOLD'
            elif 'INDIVIDUAL_PREFLIGHT_REQUIRED' in states:
                state = 'INDIVIDUAL_PREFLIGHT_REQUIRED'
            elif 'GENERATION_OR_EDITORIAL_HOLD' in states:
                state = 'GENERATION_OR_EDITORIAL_HOLD'
            elif decision.get('decision') == 'EDITORIAL_REPAIR_REQUIRED':
                state = 'EDITORIAL_REPAIR_REQUIRED'
            elif event['panels'] or event['artwork']:
                state = 'REVIEW_EXISTING_FIRST'
            else:
                state = 'PREFLIGHT_REQUIRED'
        row = dict(eventId=eid, state=state, sourceDetail=event['source']['detail'],
                         sourceDetailSha256=event['source']['detailSha256'],
                         sourceUrl=event['source']['url'],
                         decision=decision.get('decision'), reason=decision.get('reason'),
                         panelStates=[dict(panelId=p['id'], state=queue.get(p['id'], {}).get('state', 'ASSOCIATED'))
                                      for p in event['panelSlots']])
        if classification(eid, r16) == INDIVIDUAL_PREFLIGHT:
            row['visualPolicyVersion'] = 'R16'
            row['generationAuthorized'] = False
            row['preflightWorkOrder'] = ('REVIEW_EXISTING_ART_FIRST' if event['artwork'] or event['panels']
                                         else 'SOURCE_AND_RESTRICTION_PREFLIGHT')
            row['existingCandidateCount'] = len(event['artwork'])
            row['associatedPanelCount'] = len(event['panels'])
        work.append(row)
    counts = collections.Counter(w['state'] for w in work)
    anchor = {eid: d for eid, d in results.items() if d['decision'] == 'ANCHOR_VERIFIED_INTERPRETIVE'}
    base = dict(indexSha256=sha(OUT / 'release-index.json'), sourceRevision=index['sourceRevision'],
                totalEvents=len(index['events']), anchoredEvents=len(anchor),
                distinctAnchorImages=len({d['imageSha256'] for d in anchor.values()}),
                approval='NONE', rights='UNVERIFIED')
    write('event-anchor-index.json', dict(**base, events=results))
    write('event-anchor-queue.json', dict(**base, counts=dict(counts),
          policy='One primary state per event. Preflight is required before generation. Existing imagery is reviewed first.',
          events=work))
    print(json.dumps(dict(**base, counts=dict(counts)), indent=2))


if __name__ == '__main__':
    main()
