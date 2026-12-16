"""Report current private review coverage without promoting held studies."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'docs/preproduction'


def read(path):
    return json.loads((ROOT / path).read_text())


def build():
    contracts = read('data/R15_scene_contracts.json')
    catalog = read('docs/preproduction/production-review/catalog.json')
    audit = read('docs/preproduction/WEBGL_EVENT_FRAME_AUDIT.json')
    studies = read('studies/index.json')['studies']
    screens = read('docs/preproduction/SCREEN_COMPOSITION_INDEX.json')['screens']
    navigation = read('docs/preproduction/qa/NAVIGATION_REVIEW_TEST.json')
    if navigation['status'] != 'PASS':
        raise ValueError('Navigation evidence is not passing')
    captures = {r['eventId']: r for r in audit['events']}
    current = {r['id']: r for r in studies if not r.get('supersededBy')}
    sequences = {r['study']: r['manifest'] for r in
                 read('docs/preproduction/spatial-sequence-captures/index.json')['studies']}
    by_event = {}
    for sid, row in current.items():
        folder = 'studies/' + sid + '/'
        capture = folder + 'captures/' + sid + '/manifest.json'
        if not (ROOT / capture).is_file():
            capture = sequences.get(sid)
        if not capture or not (ROOT / capture).is_file():
            continue
        by_event.setdefault(row['eventId'], []).append({
            'study': sid, 'viewer': folder + 'view.html', 'captureManifest': capture,
            'model': folder + 'webgl.glb',
            'camera': folder + 'camera.json' if (ROOT / folder / 'camera.json').is_file()
                      else 'studies/camera_contracts.json',
            'status': 'HOLD'})
    events = []
    for eid, contract in contracts.items():
        source = contract['source']
        events.append({'id': eid, 'unit': source['unit'], 'kind': source['kind'],
                       'requiredSlots': 3, 'approvedSlots': 0,
                       'storedLegacyEvidence': captures[eid]['manifest'] if eid in captures else None,
                       'spatialStudies': by_event.get(eid, []),
                       'review': 'cinematic/production-review.html?event=' + eid,
                       'status': 'HOLD'})
    if len(events) != catalog['counts']['events'] or len(screens) != catalog['counts']['screens']:
        raise ValueError('Source count mismatch')
    proof = set(captures) | set(by_event)
    report = {
        'status': 'HOLD', 'founderApproval': 'PENDING',
        'scope': 'Stored evidence and review links only. No visual approval or complete event staging is implied.',
        'screens': {'required': len(screens), 'heldDesktop': len(screens), 'heldMobile': len(screens), 'approved': 0},
        'navigation': {'declared': catalog['counts']['transitions'], 'uiRoutingTest': 'docs/preproduction/qa/NAVIGATION_REVIEW_TEST.json',
                       'cinematicTransitionsApproved': 0},
        'stories': {'paths': catalog['counts']['paths'], 'events': len(events),
                    'recap': sum(e['kind'] == 'recap' for e in events),
                    'observations': sum(e['kind'] == 'observation' for e in events)},
        'panels': {'required': sum(e['requiredSlots'] for e in events),
                   'legacyStoredSlots': audit['storedFrameSlots'],
                   'eventsWithStoredWebGLEvidence': len(proof),
                   'eventsWithoutStoredWebGLEvidence': len(events) - len(proof),
                   'newSpatialStudySlots': sum(len(v) * 3 for v in by_event.values()),
                   'approved': 0},
        'eventLedger': 'docs/preproduction/LIVE_EVENT_COVERAGE.json',
        'limitations': ['Stored WebGL evidence may show only provisional geometry.',
                        'No source-specific visual approval or complete transition coverage.',
                        'Reference archive, scene fidelity, rights and founder gates remain open.']}
    return report, events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    report, events = build()
    for name, data in [('LIVE_COVERAGE.json', report), ('LIVE_EVENT_COVERAGE.json', events)]:
        path = BASE / name
        content = json.dumps(data, indent=2, ensure_ascii=False) + '\n'
        if args.check:
            if not path.is_file() or path.read_text() != content:
                raise SystemExit('Stale coverage: ' + name)
        elif not path.is_file() or path.read_text() != content:
            path.write_text(content)
    print('PASS', report['stories'], report['panels'])


if __name__ == '__main__':
    main()
