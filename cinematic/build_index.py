"""Build the private 2D review index. Only visually reviewed local dioramas enter it."""
from pathlib import Path
import json
from art_metadata_cache import ArtMetadataCache

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/preproduction'
read = lambda p: json.loads(p.read_text())
cache = ArtMetadataCache()
policy = read(ROOT / 'cinematic/art_policy.json')
blocked_hashes = set(policy['blockedSha256'])
blocked_paths = set(policy['blockedPaths'])
exclusions = {r['image']: r for r in read(ROOT / 'cinematic/fidelity_exclusions.json')}
seals = read(ROOT / 'cinematic/reviewed-art.json')
contracts = read(ROOT / 'data/R15_scene_contracts.json')
blocked_scenes = read(ROOT / 'cinematic/blocked-scenes.json')
audit_policy = read(ROOT / 'cinematic/source_audit_policy.json')
audited_holds = {}
for audit in audit_policy['holdAudits']:
    data = read(ROOT / audit['file'])
    for finding in data.get('records', data.get('rows', [])):
        if finding.get(audit['field']) == audit['value']:
            audited_holds[(finding['eventId'], finding['sha256'])] = audit['file']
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
        actual = cache.digest(path) if path.is_file() and relative not in blocked_paths else None
        if relative in exclusions:
            exclusion = exclusions[relative]
            if actual != exclusion['sha256'] or entry.get('eventId') != exclusion['eventId']:
                raise ValueError('Fidelity exclusion identity changed: ' + relative)
            continue
        reason = None
        if relative in blocked_paths:
            reason = 'BLOCKED_PATH'
        elif not path.is_file():
            reason = 'MISSING_FILE'
        elif actual in blocked_hashes:
            reason = 'BLOCKED_HASH'
        elif entry.get('flagReview') == 'PASS' and seals.get(relative) != actual:
            reason = 'REVIEW_HASH_MISMATCH'
        elif entry.get('flagReview') != 'PASS':
            reason = 'FLAG_REVIEW_PENDING'
        if reason:
            issues.append({'file': relative, 'issue': reason})
            continue
        image_digest, size = cache.image(path)
        if image_digest != actual:
            raise OSError('Artwork changed during indexing: ' + relative)
        row = {'style': 'CIRCULAR_DIORAMA', 'image': relative, 'sha256': actual,
               'size': size, 'sourceNote': entry.get('sourceNote', ''),
               'prompt': entry.get('prompt', ''), 'origin': 'AI-generated',
               'flagReview': 'PASS', 'status': ('HOLD_SOURCE_FIDELITY_REVIEW'
                   if entry.get('status') == 'SOURCE_FIDELITY_REVIEW_REQUIRED' else 'REVIEW_REQUIRED')}
        event, world = entry.get('eventId'), entry.get('world')
        audit_ref = audited_holds.get((event, row['sha256']))
        if audit_ref:
            row['status'] = 'HOLD_SOURCE_FIDELITY_REVIEW'
            row['sourceAudit'] = audit_ref
        if event in contracts:
            records.setdefault(event, []).append(row)
        elif world in ('asgard', 'wakanda', 'manhattan-2012'):
            worlds.setdefault(world, []).append(row)
        else:
            issues.append({'file': relative, 'issue': 'UNKNOWN_SOURCE_ID'})

seen_holds = {(eid, row['sha256']) for eid, rows in records.items() for row in rows}
excluded_holds = {(r['eventId'], r['sha256']) for r in exclusions.values()}
missing_holds = set(audited_holds) - seen_holds - excluded_holds
if missing_holds:
    raise ValueError('Audited image missing or changed: ' + str(sorted(missing_holds)))

preferred_paths = set(policy.get('preferredPaths', []))
available_paths = {row['image'] for group in (records, worlds) for rows in group.values() for row in rows}
if not preferred_paths <= available_paths:
    raise ValueError('Preferred artwork missing from indexed records')

for group in (records, worlds):
    for rows in group.values():
        rows.sort(key=lambda row: (row['status'] == 'HOLD_SOURCE_FIDELITY_REVIEW',
                                   row['image'] not in preferred_paths, Path(row['image']).name not in policy.get('preferredFiles', []),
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
        'art': records.get(eid, []), 'status': ('ART_SOURCE_HOLD' if eid in records and all(r['status'] == 'HOLD_SOURCE_FIDELITY_REVIEW' for r in records[eid]) else 'ART_PROPOSED') if eid in records else 'ART_BLOCKED' if eid in blocked_scenes else 'ART_UNBUILT',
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
cache.save()
(OUT / 'CINEMATIC_INDEX.json').write_text(json.dumps(data, separators=(',', ':')))
summary = {'mode': data['mode'], 'titles': len(titles), 'events': len(events),
           'requiredPanelSlots': len(events) * 3, 'eventsWithDiorama': len(records),
           'dioramaImages': sum(map(len, records.values())), 'dioramaWorlds': len(worlds),
           'eventsWithoutDiorama': len(events) - len(records),
           'blockedOrExcludedEvents': sum(e['status'] == 'ART_BLOCKED' for e in events.values()),
           'proposedFramingSlots': len(records) * 3,
           'sourceFidelityHoldEvents': sum(e['status'] == 'ART_SOURCE_HOLD' for e in events.values()), 'approvedPanels': 0, 'issues': issues,
           'note': 'Framing phases reuse one image. Independent shots and founder approval remain open.'}
(OUT / 'CINEMATIC_COVERAGE.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary, indent=2))
