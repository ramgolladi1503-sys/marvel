"""Render proposed 2D framing panels from sealed source artwork."""
from pathlib import Path
import hashlib
import json
import re
from PIL import Image, ImageOps
from panel_renderer import PHASES, crop_box, render_frame

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/preproduction/cinematic-panels'
read = lambda p: json.loads(p.read_text())
def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def main():
    config = read(ROOT / 'cinematic/panel_style.json')
    if not config['enabled']:
        print('Panel rendering disabled by configuration')
        return
    if config['format'] != 'webp' or not 1 <= config['quality'] <= 100:
        raise ValueError('Unsupported format or quality')
    index = read(ROOT / 'docs/preproduction/CINEMATIC_INDEX.json')
    seals = read(ROOT / 'cinematic/reviewed-art.json')
    policy = read(ROOT / 'cinematic/art_policy.json')
    direction = read(ROOT / 'cinematic/direction.json')
    OUT.mkdir(parents=True, exist_ok=True)
    manifest_path = OUT / 'manifest.json'
    previous = read(manifest_path).get('events', {}) if manifest_path.exists() else {}
    version = hashlib.sha256(json.dumps(config, sort_keys=True).encode() +
                            (ROOT / 'cinematic/panel_renderer.py').read_bytes() +
                            Path(__file__).read_bytes()).hexdigest()
    events = {}
    rendered = reused = 0
    for eid, event in index['events'].items():
        if not re.fullmatch(r'[A-Za-z0-9_.-]+', eid) or eid in ('.', '..'):
            raise ValueError('Unsafe event ID')
        rows = event.get('art') or []
        row = next((r for r in rows if r.get('style') == 'CIRCULAR_DIORAMA'
                    and r.get('flagReview') == 'PASS'), None)
        if not row:
            events[eid] = {'status': 'UNBUILT', 'reason': event.get('blockReason')}
            continue
        rel = row['image']
        path = (ROOT / rel).resolve()
        if (not path.is_relative_to(ROOT) or rel in policy['blockedPaths']
            or row['sha256'] in policy['blockedSha256']
            or seals.get(rel) != row['sha256'] or digest(path) != row['sha256']):
            raise ValueError('Artwork failed review seal for ' + eid)
        focal = direction.get('focalPoints', {}).get(eid, {})
        focus = [focal['x'], focal['y']] if focal.get('image') == path.name else config['defaultFocus']
        signature = hashlib.sha256(json.dumps([version, row['sha256'], focus],
                                               sort_keys=True).encode()).hexdigest()
        old = previous.get(eid, {})
        if old.get('signature') == signature and all(
            (ROOT / f['file']).is_file() and digest(ROOT / f['file']) == f['sha256']
            for f in old.get('frames', [])) and len(old.get('frames', [])) == len(PHASES):
            events[eid] = old
            reused += len(PHASES)
            continue
        frames = []
        folder = OUT / eid
        folder.mkdir(exist_ok=True)
        with Image.open(path) as raw:
            image = ImageOps.exif_transpose(raw).convert('RGB')
            for phase in PHASES:
                target = folder / (phase + '.webp')
                tmp = folder / (phase + '.tmp')
                render_frame(image, phase, focus, config).save(
                    tmp, format='WEBP', quality=config['quality'], method=4)
                tmp.replace(target)
                frames.append({'phase': phase, 'file': str(target.relative_to(ROOT)),
                               'sha256': digest(target), 'crop': crop_box(image.size, phase, focus, config)})
                rendered += 1
        events[eid] = {'status': 'PROPOSED_2D_CROP_REVIEW_REQUIRED',
                       'source': rel, 'sourceSha256': row['sha256'], 'focus': focus,
                       'signature': signature, 'frames': frames}
    result = {'version': 1, 'renderer': 'Pillow 2D crop and fit',
              'limitations': 'One source image per event. Crops are not independent shots or spatial views.',
              'config': config, 'events': events}
    tmp = OUT / 'manifest.tmp'
    tmp.write_text(json.dumps(result, separators=(',', ':')) + '\n')
    tmp.replace(manifest_path)
    print(f'Rendered {rendered} frames, reused {reused}, indexed {len(events)} events')

if __name__ == '__main__':
    main()
