"""Expand the review index into source-linked panel slots and navigation proposals."""
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
out = root / 'docs/preproduction'
read = lambda p: json.loads(p.read_text())
index = read(out / 'CINEMATIC_INDEX.json')
direction = read(root / 'cinematic/direction.json')
source = read(root / 'data/r6_shooting_registry.json')['chapters']
contracts = read(root / 'data/R15_scene_contracts.json')
screens = read(out / 'SCREEN_MANIFEST.json')
transitions = read(out / 'TRANSITIONS.json')
panel_manifest = out / 'cinematic-panels/manifest.json'
rendered = read(panel_manifest)['events'] if panel_manifest.exists() else {}
director = read(out / 'CINEMATIC_DIRECTOR.json')
directed = {s['id']: s for p in director['paths'] for s in p['recap'] + p['observations']}
assert set(directed) == set(index['events'])
paths = []
for chapter in source:
    panels = []
    for eid in chapter['story'] + chapter['observations']:
        event = index['events'][eid]
        image = event['art'][0] if event['art'] else None
        for slot, phase in enumerate(('establish', 'approach', 'hold'), 1):
            panels.append({
                'id': f'{eid}/{slot}', 'eventId': eid, 'kind': event['kind'],
                'phase': phase, 'status': ('HOLD_SOURCE_FIDELITY_REVIEW' if image and image.get('status') == 'HOLD_SOURCE_FIDELITY_REVIEW' else 'FRAMING_PROPOSED' if image else 'UNBUILT'),
                'blockReason': event.get('blockReason'),
                'image': image['image'] if image else None,
                'imageSha256': image['sha256'] if image else None,
                'independentShot': False,
                'renderedPanel': next((f for f in rendered.get(eid, {}).get('frames', [])
                                       if f['phase'] == phase and image and
                                       rendered[eid].get('sourceSha256') == image['sha256']), None),
                'camera': {'startScale': direction['camera']['startScale'] if slot < 3 else direction['camera']['endScale'],
                           'endScale': direction['camera']['startScale'] if slot == 1 else direction['camera']['endScale'],
                           'mode': 'STILL' if slot != 2 else '2D_SCALE'},
                'directorCue': directed[eid].get('cameraProposal') or direction.get('moves', {}).get(eid),
                'sound': {k: directed[eid]['sound'][k] for k in
                          ('track', 'file', 'default', 'fadeInSeconds', 'fadeOutSeconds')},
                'visitorAction': 'Reveal moment' if slot == 2 else 'Continue when ready' if slot == 3 else 'Inspect scene',
                'permission': chapter['id'], 'sourcePage': event['sourcePage'],
                'sourceUrl': event['sourceUrl'],
                'focalPoint': direction.get('focalPoints', {}).get(eid),
                'sourceDirection': contracts[eid]['camera']
            })
    paths.append({'id': chapter['id'], 'title': chapter['title'],
                  'recap': chapter['story'], 'observations': chapter['observations'], 'panels': panels})
result = {'version': 1, 'mode': '2D_CINEMATIC_PROPOSAL',
          'limitations': 'Slots reuse a single image when available. Independent shots and founder approval remain pending.',
          'screens': [{'id': s['id'], 'board': s['board'], 'desktop': s['desktop'], 'mobile': s['mobile'],
                       'artwork': s.get('study_asset'), 'approval': s['visual_approval']} for s in screens],
          'transitions': transitions, 'paths': paths}
(out / 'CINEMATIC_STORYBOARD.json').write_text(json.dumps(result, separators=(',', ':')))
print('Indexed', len(paths), 'paths,', sum(len(p['panels']) for p in paths), 'slots,',
      len(screens), 'screens and', len(transitions), 'transitions')
