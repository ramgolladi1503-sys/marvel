"""Measure movement and final hold in the private motion studies."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

BASE = Path(__file__).resolve().parents[1] / 'docs/preproduction'


def frame(path, seconds):
    return subprocess.check_output([
        'ffmpeg', '-hide_banner', '-loglevel', 'error', '-ss', str(seconds),
        '-i', str(path), '-frames:v', '1', '-vf', 'scale=320:180',
        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'
    ], timeout=30)


def delta(a, b):
    if len(a) != 320 * 180 * 3 or len(b) != len(a):
        raise ValueError('Unexpected decoded frame size')
    return sum(abs(x - y) for x, y in zip(a, b)) / len(a)


def measure(base=BASE):
    manifest = json.loads((base / 'cinematic-motion/manifest.json').read_text())
    rows = []
    for row in manifest['rows']:
        path = (base / row['clip']).resolve()
        if not path.is_relative_to(base.resolve()) or not path.is_file():
            raise ValueError('Unsafe clip path')
        if hashlib.sha256(path.read_bytes()).hexdigest() != row['clipSha256']:
            raise ValueError('Clip hash mismatch')
        a, b, c, d = [frame(path, t) for t in (0, 3.5, 4.5, 5.5)]
        move, hold = delta(a, b), delta(c, d)
        if move < 2 or hold > move * 0.6:
            raise ValueError('Movement or final hold needs review: ' + row['eventId'])
        rows.append({'eventId': row['eventId'], 'clipSha256': row['clipSha256'],
                     'movementMeanAbsoluteRgbDelta': round(move, 3),
                     'holdMeanAbsoluteRgbDelta': round(hold, 3)})
    return {'version': 1, 'method': '320x180 RGB frame differences at 0/3.5s and 4.5/5.5s',
            'note': 'Pixel differences do not establish semantic focus or source fidelity.', 'rows': rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = measure()
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result['rows'], indent=2))


if __name__ == '__main__':
    main()
