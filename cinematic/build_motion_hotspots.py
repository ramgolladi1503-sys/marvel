"""Build source-bound 2D interaction points for the private motion studies."""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image
from render_motion_studies import CAMERAS

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'docs/preproduction'
OUTPUT = BASE / 'cinematic-motion/hotspots.json'
# Pixel coordinates on the original still, reviewed at full size.
POINTS = {
    'w39.1-1': (1300, 245, 'Marked calendar'),
    'w39.2-1': (1000, 680, 'Toy helicopter'),
    'w42.4-s1': (730, 438, 'Coin'),
    'w15-s5': (740, 260, 'Ball'),
    'w44.3-s1': (800, 300, 'Central dancers'),
    'w45.6-s1': (820, 85, 'Joined hands'),
    'w53.5-7': (730, 530, 'Offered plate'),
    'w79.2-2': (890, 550, 'Pages'),
    'w51.4-3': (710, 530, 'Family photographs'),
    'w53.1-s1': (880, 370, 'Raised glasses'),
    'w39.3-2': (1130, 200, 'Floating utensils'),
    'w42.6-8': (850, 420, 'Welcoming doorway'),
    'w79.1-3': (760, 310, 'Greeting'),
    'w79.1-5': (710, 370, 'Phone'),
    'w45.7-s1': (820, 300, 'Phone'),
}


def build():
    manifest = json.loads((BASE / 'cinematic-motion/manifest.json').read_text())
    rows = {}
    if {r['eventId'] for r in manifest['rows']} != set(POINTS):
        raise ValueError('Every motion study requires one reviewed point')
    for row in manifest['rows']:
        eid = row['eventId']
        path = (ROOT / row['image']).resolve()
        if not path.is_relative_to(ROOT) or hashlib.sha256(path.read_bytes()).hexdigest() != row['sha256']:
            raise ValueError('Source image mismatch: ' + eid)
        with Image.open(path) as image:
            width, height = image.size
        x, y, label = POINTS[eid]
        if not (0 < x < width and 0 < y < height):
            raise ValueError('Point outside image: ' + eid)
        start, end, bx, by, _ = CAMERAS[eid]
        rows[eid] = {'imageSha256': row['sha256'], 'clipSha256': row['clipSha256'],
                     'sourceWidth': width, 'sourceHeight': height,
                     'x': x, 'y': y, 'label': label,
                     'camera': [start, end, bx, by]}
    return {'version': 1, 'mode': 'PRIVATE_2D_HOTSPOTS', 'events': rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    rendered = json.dumps(build(), indent=2) + '\n'
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text() != rendered:
            parser.exit(1, 'Hotspot manifest missing or stale\n')
    else:
        OUTPUT.write_text(rendered)
    print('PASS: source-bound motion hotspots')


if __name__ == '__main__':
    main()
