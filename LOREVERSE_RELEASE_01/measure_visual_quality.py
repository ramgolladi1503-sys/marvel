#!/usr/bin/env python3
"""Separate structural coverage from the bounded visual review ledger."""
import collections
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageChops

OUT = Path(__file__).resolve().parent
index = json.loads((OUT / 'release-index.json').read_text())
ledger = json.loads((OUT / 'visual-quality-review.json').read_text())['records']
queue = json.loads((OUT / 'visual-production-queue.json').read_text())['panels']
panels = {p['id']: p for e in index['events'].values() for p in e['panels']}
reviewed = {pid for r in ledger if r['decision'] == 'PROVISIONAL_VISUAL_MATCH'
            for pid in r['activePanelIds'] if pid in panels}
for r in ledger:
    for pid in r['activePanelIds']:
        assert pid in panels, f'Missing reviewed panel {pid}'
        p = panels[pid]
        assert p['sha256'] == r['sha256'] or any(
            q.get('panelId') == pid and q.get('sha256') == p['sha256']
            for q in r.get('panelReviews', [])), f'Review hash mismatch {pid}'
verification = json.loads((OUT / 'visual-coverage-verification.json').read_text())['records']
verified = set()
for record in verification:
    event = index['events'][record['eventId']]
    assert event['source']['detailSha256'] == record['sourceDetailSha256']
    assert record['continuity'] and record['approval'] == 'NONE'
    for review in record['panels']:
        p = panels[review['panelId']]
        assert p['sha256'] == review['imageSha256']
        assert (p.get('renderedSha256') or p['sha256']) == review['renderedSha256']
        assert review['decision'] == 'VERIFIED_VISUAL_INTERPRETIVE'
        verified.add(review['panelId'])
for study in json.loads((OUT / 'new-artwork.json').read_text()):
    for crop in study.get('focusCropHistory', []):
        root = OUT.parent
        source, output = root / crop['sourcePath'], root / crop['outputPath']
        assert hashlib.sha256(source.read_bytes()).hexdigest() == crop['sourceSha256']
        assert hashlib.sha256(output.read_bytes()).hexdigest() == crop['outputSha256']
        x, y, w, h = crop['crop']
        with Image.open(source) as original, Image.open(output) as derived:
            expected = original.crop((x, y, x+w, y+h)).convert('RGB')
            actual = derived.convert('RGB')
            assert expected.size == actual.size and ImageChops.difference(expected, actual).getbbox() is None

verified_sources = collections.Counter(panels[pid]['sha256'] for pid in verified)
verified_renders = collections.Counter(panels[pid].get('renderedSha256') or panels[pid]['sha256'] for pid in verified)
counts = collections.Counter(p['sha256'] for p in panels.values())
new_images = {panels[pid]['sha256'] for pid in reviewed}
result = {
    'indexSha256': hashlib.sha256((OUT / 'release-index.json').read_bytes()).hexdigest(),
    'totalSlots': sum(len(e['panelSlots']) for e in index['events'].values()),
    'associatedPanels': len(panels),
    'verifiedVisuallyCoveredPanels': len(verified),
    'verifiedSourceImages': len(verified_sources),
    'verifiedRepeatedSourcePositions': sum(n-1 for n in verified_sources.values()),
    'verifiedRepeatedRenderedPositions': sum(n-1 for n in verified_renders.values()),
    'verifiedSourceLinkedEventBeatGroups': len(verification),
    'verifiedBeatScope': 'One locally reviewed source-linked beat group per event in the verification ledger; global narrative uniqueness is unverified.',
    'verificationScope': 'Locally inspected source-linked interpretive sequences; other panels are unverified, rights and founder approval remain separate.',
    'distinctSourceImages': len(counts),
    'distinctRenderedImages': len({p.get('renderedSha256') or p['sha256'] for p in panels.values()}),
    'repeatedSourceImagePositions': sum(n - 1 for n in counts.values()),
    'visuallyReviewedProvisionalPanelsInTargetedLedger': len(reviewed),
    'distinctSourceImagesInTargetedLedger': len(new_images),
    'provisionalVisibleActionOrConsequenceBeats': sum(
        r.get('beatAssessment', {}).get('status') == 'PROVISIONAL_VISIBLE_ACTION_OR_CONSEQUENCE' for r in ledger),
    'contextOnlyStudies': sum(r.get('beatAssessment', {}).get('status') == 'CONTEXT_ONLY' for r in ledger),
    'reviewedLegacyPanels': None,
    'distinctNarrativeBeatsAcrossRelease': None,
    'qualityNote': 'Targeted ledger records source-linked interpretive matches, including establishing context. Full legacy visual suitability, narrative beat uniqueness and rights have not been verified.',
    'unassociatedPanels': len(queue),
    'queueStates': dict(collections.Counter(q['state'] for q in queue.values())),
    'since705Baseline': {
        'netAssociations': len(panels) - 705,
        'targetedProvisionalPanels': len(reviewed),
        'provisionalVisibleActionOrConsequenceBeats': sum(r.get('beatAssessment', {}).get('status') == 'PROVISIONAL_VISIBLE_ACTION_OR_CONSEQUENCE' for r in ledger),
        'contextOnlyStudies': sum(r.get('beatAssessment', {}).get('status') == 'CONTEXT_ONLY' for r in ledger),
        'repeatedAssociationsWithinTargetedLedger': len(reviewed) - len(new_images),
        'note': 'The 705 baseline is a count, not a frozen per-panel quality ledger. Targeted records cover recent additions only.'
    },
}
assert result['totalSlots'] == len(panels) + len(queue)
(OUT / 'visual-quality-metrics.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
