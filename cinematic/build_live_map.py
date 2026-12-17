"""Map local image candidates to source events without promoting unreviewed art."""
from pathlib import Path
import argparse
import json
import re
import time
from art_metadata_cache import ArtMetadataCache

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/preproduction'
ART = OUT / 'cinematic-art'
read = lambda p: json.loads(p.read_text())
def build():
    cache = ArtMetadataCache()
    contracts = read(ROOT / 'data/R15_scene_contracts.json')
    index = read(OUT / 'CINEMATIC_INDEX.json')
    seals = read(ROOT / 'cinematic/reviewed-art.json')
    policy = read(ROOT / 'cinematic/art_policy.json')
    historical = read(ROOT / 'cinematic/historical-art-map.json')
    exclusions = {r['image']: r for r in read(ROOT / 'cinematic/fidelity_exclusions.json')}
    indexed = {row['image']: row['sha256'] for event in index['events'].values() for row in event['art']}
    indexed.update({row['image']: row['sha256'] for rows in index['worlds'].values() for row in rows})
    held = {row['image'] for event in index['events'].values() for row in event['art']
            if row.get('status') == 'HOLD_SOURCE_FIDELITY_REVIEW'}
    records, known = [], set()
    def add(path, event_id=None, world=None, review=None, association='PROVENANCE'):
        path = path.resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            return
        rel = str(path.relative_to(ROOT))
        known.add(rel)
        sha = cache.digest(path)
        if rel in exclusions and exclusions[rel]['sha256'] == sha:
            state = 'EXCLUDED_FIDELITY'
        elif rel in policy['blockedPaths'] or sha in policy['blockedSha256']:
            state = 'BLOCKED'
        elif association == 'HISTORICAL_PROVENANCE' and historical.get(rel, {}).get('sha256') == sha:
            state = 'ARCHIVED_SUPERSEDED'
        elif event_id and event_id not in contracts:
            state = 'UNKNOWN_SOURCE_ID'
        elif not event_id and not world:
            state = 'UNASSIGNED'
        elif rel in held and indexed.get(rel) == sha:
            state = 'HOLD_SOURCE_FIDELITY_REVIEW'
        elif indexed.get(rel) == sha and seals.get(rel) == sha and review == 'PASS':
            state = 'INDEXED'
        elif review == 'PASS':
            state = 'REVIEWED_AWAITING_INDEX'
        else:
            state = 'PENDING_REVIEW'
        source = contracts.get(event_id, {}).get('source', {})
        records.append({'file': rel, 'sha256': sha, 'eventId': event_id, 'world': world,
                        'association': association, 'status': state, 'title': source.get('title'),
                        'unit': source.get('unit'), 'kind': source.get('kind'),
                        'detail': source.get('source_detail'),
                        'slots': [f'{event_id}/{n}' for n in (1, 2, 3)] if event_id in contracts else [],
                        'reviewUrl': ('../cinematic/panels.html?event=' + event_id if state == 'HOLD_SOURCE_FIDELITY_REVIEW'
                         else '../cinematic/index.html?event=' + event_id if state == 'INDEXED' else None)
                        if event_id in contracts else None})
    for manifest in sorted(ART.rglob('provenance.json')):
        if 'diorama' not in manifest.parts or manifest.name.startswith('._'):
            continue
        for row in read(manifest):
            add(manifest.parent / row['file'], row.get('eventId'), row.get('world'), row.get('flagReview'))
    for folder in sorted(ART.rglob('diorama')):
        for manifest in sorted(folder.glob('*.json')):
            if manifest.name in ('provenance.json', 'rejections.json') or manifest.name.startswith('._'):
                continue
            row = read(manifest)
            if not isinstance(row, dict) or not row.get('eventId'):
                continue
            image = folder / (row.get('file') or row.get('filename') or (manifest.stem + '.png'))
            if str(image.relative_to(ROOT)) not in known:
                add(image, row.get('eventId'), row.get('world'), row.get('flagReview'), 'PER_IMAGE_MANIFEST')
        for path in sorted(folder.glob('*.png')):
            if path.name.startswith('._') or str(path.relative_to(ROOT)) in known:
                continue
            old = historical.get(str(path.relative_to(ROOT)))
            if old and old['sha256'] == cache.digest(path):
                add(path, old.get('eventId'), old.get('world'), association='HISTORICAL_PROVENANCE')
                continue
            match = re.match(r'^(w\d+(?:\.\d+)?-s?\d+)(?:-|\.|$)', path.name)
            candidate = match.group(1) if match and match.group(1) in contracts else None
            add(path, candidate, association='FILENAME_CANDIDATE' if candidate else 'UNASSIGNED')
    by_event = {}
    for row in records:
        if row['eventId'] in contracts:
            by_event.setdefault(row['eventId'], []).append(row['file'])
    counts = {}
    for row in records:
        counts[row['status']] = counts.get(row['status'], 0) + 1
    result = {'version': 1, 'counts': counts, 'images': records, 'events': by_event,
              'note': 'Filename candidates are unconfirmed. Only indexed reviewed artwork opens in the atlas.'}
    target = OUT / 'CINEMATIC_ART_MAP.json'
    temp = target.with_suffix('.json.tmp')
    cache.save()
    temp.write_text(json.dumps(result, separators=(',', ':')))
    temp.replace(target)
    print(json.dumps(counts), flush=True)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--watch', type=int, default=0, help='Refresh interval in seconds')
    args = parser.parse_args()
    if args.watch and args.watch < 30:
        parser.error('Watch interval must be at least 30 seconds')
    while True:
        try:
            build()
        except (OSError, ValueError, KeyError) as exc:
            if not args.watch:
                raise
            print('Map refresh deferred:', exc, flush=True)
        if not args.watch:
            break
        time.sleep(args.watch)
