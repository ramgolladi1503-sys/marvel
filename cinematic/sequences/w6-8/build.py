"""Bind the declared New York continuation to existing geometry."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
SHOTS = [('City approach', 'w6-8', 'newyork-w6-s8-r2', 2.5, 5.5),
         ('Portal context', 'w6-9', 'newyork-portal-w6-9', 4, 5.5)]


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def build():
    contracts = json.loads((ROOT / 'data/R15_scene_contracts.json').read_text())
    first, second = (contracts[eid] for _, eid, _, _, _ in SHOTS)
    if first['interaction'].get('next') != 'w6-9':
        raise ValueError('Continuation is not source declared')
    if first['source']['unit'] != second['source']['unit']:
        raise ValueError('Cross-title permission required')
    shots = []
    for label, eid, study, duration, rail_duration in SHOTS:
        folder = ROOT / 'studies' / study
        source = json.loads((folder / 'source.json').read_text())
        rail = json.loads((folder / 'camera.json').read_text())
        if source['eventId'] != eid or rail['eventId'] != eid:
            raise ValueError('Source mismatch')
        if source['source'] != contracts[eid] or rail_duration > rail['keys'][-1]['time']:
            raise ValueError('Source or rail mismatch')
        files = {name: {'path': str((folder / name).relative_to(ROOT)),
                        'sha256': sha(folder / name)}
                 for name in ('source.json', 'camera.json', 'webgl.json', 'webgl.glb')}
        shots.append({'label': label, 'eventId': eid, 'study': study, 'duration': duration,
                      'railDuration': rail_duration, 'files': files})
    return {'title': 'New York continuation', 'eventId': 'w6-8',
            'status': 'HOLD_EDITORIAL_PROPOSAL', 'transition': 'cut',
            'reason': 'Source-declared next event, same title', 'shots': shots}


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
    print('PASS source-bound sequence')
