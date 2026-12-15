"""Validate the captured private shot-study browser evidence."""
import hashlib
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'docs/preproduction/shot-study-qa'


def validate():
    evidence = json.loads((BASE / 'evidence.json').read_text())
    shots = json.loads((ROOT / 'docs/preproduction/cinematic-shot-studies/manifest.json').read_text())
    expected = {((1280, 800), p) for p in ('establish', 'approach', 'hold')}
    expected |= {((390, 844), p) for p in ('establish', 'approach', 'hold')}
    seen = set()
    for row in evidence['rows']:
        key = (tuple(row['viewport']), row['phase'])
        if key not in expected or key in seen or row['pageErrors']:
            raise ValueError('Invalid evidence row')
        seen.add(key)
        if row['eventId'] not in shots['events']:
            raise ValueError('Unknown event')
        file = (BASE / row['file']).resolve()
        if not file.is_relative_to(BASE) or hashlib.sha256(file.read_bytes()).hexdigest() != row['sha256']:
            raise ValueError('Screenshot hash mismatch')
        with Image.open(file) as image:
            if image.width != key[0][0] or image.height < key[0][1]:
                raise ValueError('Unexpected screenshot dimensions')
    if seen != expected or evidence['approval'] != 'NONE':
        raise ValueError('Incomplete or incorrectly approved evidence')
    print('PASS: six hash-bound browser screenshots, private review only')


if __name__ == '__main__':
    validate()
