"""Bind the two existing Asgard geometry states to one matched camera."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
FOLDER = ROOT / 'studies/asgard-w4-9-r3'


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def build():
    source = json.loads((FOLDER / 'source.json').read_text())
    rail = json.loads((FOLDER / 'camera.json').read_text())
    states = json.loads((FOLDER / 'states.json').read_text())
    if any(x['eventId'] != 'w4-9' for x in (source, rail, states)):
        raise ValueError('Source mismatch')
    if [s['id'] for s in states['states']] != ['intact', 'severed']:
        raise ValueError('Unexpected state inventory')
    shots = []
    for state, label in zip(states['states'], ['Intact crossing', 'Changed crossing']):
        geometry = FOLDER / state['file']
        if sha(geometry) != state['sha256']:
            raise ValueError('State geometry hash mismatch')
        files = {}
        for name, path in [('source.json', FOLDER / 'source.json'),
                           ('camera.json', FOLDER / 'camera.json'),
                           ('webgl.json', FOLDER / 'webgl.json'),
                           ('webgl.glb', geometry)]:
            files[name] = {'path': str(path.relative_to(ROOT)), 'sha256': sha(path)}
        shots.append({'label': label, 'eventId': 'w4-9',
                      'study': 'asgard-' + state['id'], 'duration': 3,
                      'railStart': 0 if state['id'] == 'intact' else 3.4,
                      'railDuration': 3.4 if state['id'] == 'intact' else 0, 'files': files})
    return {'title': 'Asgard crossing comparison', 'eventId': 'w4-9',
            'status': 'HOLD_EDITORIAL_PROPOSAL', 'transition': 'cut',
            'reason': 'Matched camera across two separately modeled states', 'shots': shots}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    content = json.dumps(build(), indent=2) + '\n'
    path = HERE / 'manifest.json'
    if args.check:
        if path.read_text() != content:
            raise SystemExit('Sequence manifest is stale')
    else:
        path.write_text(content)
    print('PASS matched-state sequence')
