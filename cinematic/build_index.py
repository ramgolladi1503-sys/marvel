"""Build the private 2D review index. Only visually reviewed local dioramas enter it."""
from pathlib import Path
import hashlib
import json
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/preproduction'
read = lambda p: json.loads(p.read_text())
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
policy = read(ROOT / 'cinematic/art_policy.json')
blocked_hashes = set(policy['blockedSha256'])
blocked_paths = set(policy['blockedPaths'])
seals = read(ROOT / 'cinematic/reviewed-art.json')
contracts = read(ROOT / 'data/R15_scene_contracts.json')
blocked_scenes = read(ROOT / 'cinematic/blocked-scenes.json')
interactions = read(ROOT / 'data/R10_interactions.json')
chapters = read(ROOT / 'data/r6_shooting_registry.json')['chapters']
titles = {x['id']: x['title'] for x in chapters}
records, worlds, issues = {}, {}, []

for manifest in sorted((OUT / 'cinematic-art').rglob('provenance.json')):
    if manifest.name.startswith('._') or 'diorama' not in manifest.parts:
        continue
    for entry in read(manifest):
        path = (manifest.parent / entry['file']).resolve()
        if not path.is_relative_to(ROOT):
            raise ValueError('Artwork path escapes project')
        relative = str(path.relative_to(ROOT))
        reason = None
        if relative in blocked_paths:
            reason = 'BLOCKED_PATH'
        elif not path.is_file():
            reason = 'MISSING_FILE'
        elif digest(path) in blocked_hashes:
            reason = 'BLOCKED_HASH'
        elif entry.get('flagReview') == 'PASS' and seals.get(relative) != digest(path):
            reason = 'REVIEW_HASH_MISMATCH'
        elif entry.get('flagReview') != 'PASS':
            reason = 'FLAG_REVIEW_PENDING'
        if reason:
            issues.append({'file': relative, 'issue': reason})
            continue
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            size = list(im.size)
        row = {'style': 'CIRCULAR_DIORAMA', 'image': relative, 'sha256': digest(path),
               'size': size, 'sourceNote': entry.get('sourceNote', ''),
               'prompt': entry.get('prompt', ''), 'origin': 'AI-generated',
               'flagReview': 'PASS', 'status': 'REVIEW_REQUIRED'}
        event, world = entry.get('eventId'), entry.get('world')
        if event in contracts:
            records.setdefault(event, []).append(row)
        elif world in ('asgard', 'wakanda', 'manhattan-2012'):
            worlds.setdefault(world, []).append(row)
        else:
            issues.append({'file': relative, 'issue': 'UNKNOWN_SOURCE_ID'})

for group in (records, worlds):
    for rows in group.values():
        rows.sort(key=lambda row: (Path(row['image']).name not in policy.get('preferredFiles', []),
                                   'horizontal' not in Path(row['image']).stem))

events = {}
for eid, contract in contracts.items():
    source, interaction = contract['source'], interactions.get(eid, {})
    events[eid] = {
        'id': eid, 'unit': source['unit'], 'title': titles.get(source['unit'], source.get('title')),
        'kind': source['kind'], 'detail': source['source_detail'], 'location': source.get('location'),
        'sourcePage': source.get('source_page'), 'sourceUrl': source.get('plot_source'),
        'sourceCamera': contract.get('camera'), 'sourceAudio': contract.get('audio'),
        'geography': contract.get('geography'), 'interaction': interaction.get('discover'),
        'next': interaction.get('next'), 'previous': interaction.get('previous'),
        'related': [{'target': x['target'], 'relationship': x.get('relationship'),
                     'gate': x.get('gate')} for x in interaction.get('related', [])],
        'art': records.get(eid, []), 'status': 'ART_PROPOSED' if eid in records else 'ART_BLOCKED' if eid in blocked_scenes else 'ART_UNBUILT',
        'blockReason': blocked_scenes.get(eid) if eid not in records else None
    }
world_links = {}
for world, terms in {'asgard': ['asgard'], 'wakanda': ['wakanda'],
                     'manhattan-2012': ['manhattan', 'new york']}.items():
    world_links[world] = [eid for eid, e in events.items()
                          if any(t in (e.get('location') or '').lower() for t in terms)]
data = {'version': 2, 'chapters': [{'id': t['id'], 'title': t['title'], 'story': t['story'], 'observations': t['observations']} for t in chapters],
        'worldLinks': world_links, 'mode': '2D_CINEMATIC_STUDY',
        'worlds': worlds, 'events': events, 'issues': issues}
(OUT / 'CINEMATIC_INDEX.json').write_text(json.dumps(data, separators=(',', ':')))
summary = {'mode': data['mode'], 'titles': len(titles), 'events': len(events),
           'requiredPanelSlots': len(events) * 3, 'eventsWithDiorama': len(records),
           'dioramaImages': sum(map(len, records.values())), 'dioramaWorlds': len(worlds),
           'eventsWithoutDiorama': len(events) - len(records),
           'blockedOrExcludedEvents': sum(e['status'] == 'ART_BLOCKED' for e in events.values()),
           'proposedFramingSlots': len(records) * 3, 'approvedPanels': 0, 'issues': issues,
           'note': 'Framing phases reuse one image. Independent shots and founder approval remain open.'}
(OUT / 'CINEMATIC_COVERAGE.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary, indent=2))
