"""Render alternate source-bound 2D shot studies from reviewed motion stills."""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image
from panel_renderer import render_frame, crop_box, PHASES

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'docs/preproduction'
OUT = BASE / 'cinematic-shot-studies'
CONFIG = json.loads((ROOT / 'cinematic/shot_study_style.json').read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(render=False):
    if CONFIG.get('version') != 1 or CONFIG.get('enabled') is not True:
        raise ValueError('Shot studies disabled or unsupported configuration')
    motion = json.loads((BASE / 'cinematic-motion/manifest.json').read_text())
    points = json.loads((BASE / 'cinematic-motion/hotspots.json').read_text())['events']
    board = json.loads((BASE / 'CINEMATIC_STORYBOARD.json').read_text())
    slots = {p['id']: p for path in board['paths'] for p in path['panels']}
    events = {}
    for row in motion['rows']:
        eid = row['eventId']
        if not eid.replace('.', '').replace('-', '').isalnum():
            raise ValueError('Invalid event ID')
        source = (ROOT / row['image']).resolve()
        point = points[eid]
        if not source.is_relative_to(ROOT) or digest(source) != row['sha256']:
            raise ValueError('Source mismatch: ' + eid)
        if point['imageSha256'] != row['sha256']:
            raise ValueError('Point mismatch: ' + eid)
        focus = (point['x'] / point['sourceWidth'], point['y'] / point['sourceHeight'])
        frames = []
        with Image.open(source) as image:
            for number, phase in enumerate(PHASES, 1):
                slot = slots[f'{eid}/{number}']
                if slot['phase'] != phase or slot['imageSha256'] != row['sha256']:
                    raise ValueError('Slot mismatch: ' + eid)
                file = OUT / eid / (phase + '.webp')
                if render:
                    file.parent.mkdir(parents=True, exist_ok=True)
                    render_frame(image, phase, focus, CONFIG).save(file, 'WEBP', quality=90, method=6)
                with Image.open(file) as frame:
                    if frame.size != (CONFIG['width'], CONFIG['height']):
                        raise ValueError('Invalid frame size')
                frames.append({'slotId': slot['id'], 'phase': phase,
                               'file': str(file.relative_to(ROOT)), 'sha256': digest(file),
                               'crop': list(crop_box(image.size, phase, focus, CONFIG))})
        events[eid] = {'source': row['image'], 'sourceSha256': row['sha256'],
                       'focusLabel': point['label'], 'focusVerification': 'NEEDS_REVIEW', 'frames': frames,
                       'status': 'HOLD_SOURCE_FIDELITY_REVIEW'}
    return {'version': 1, 'mode': 'PRIVATE_2D_SHOT_STUDIES',
            'method': 'Crops of a single still, not independent shots', 'events': events}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--render', action='store_true')
    args = parser.parse_args()
    result = json.dumps(build(args.render), indent=2) + '\n'
    manifest = OUT / 'manifest.json'
    if args.render:
        manifest.write_text(result)
    elif not manifest.exists() or manifest.read_text() != result:
        parser.exit(1, 'Shot study manifest is missing or stale\n')
    print('PASS: source-bound shot studies')


if __name__ == '__main__':
    main()
