"""Bind the proposed valley and throne shots to their source and geometry."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
SHOTS = [('valley', 'wakanda-w18-1-r4', 2, 3), ('throne', 'throne-w18-1', 6.5, 6)]


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def build():
    shots = []
    for label, study, duration, rail_duration in SHOTS:
        folder = ROOT / 'studies' / study
        source = json.loads((folder / 'source.json').read_text())
        rail = json.loads((folder / 'camera.json').read_text())
        if source['eventId'] != 'w18-1' or rail['eventId'] != 'w18-1':
            raise ValueError('Source mismatch')
        if rail_duration > rail['keys'][-1]['time']:
            raise ValueError('Shot exceeds camera rail')
        files = {name: {'path': str((folder / name).relative_to(ROOT)),
                        'sha256': sha(folder / name)}
                 for name in ('source.json', 'camera.json', 'webgl.json', 'webgl.glb')}
        shots.append({'label': label, 'eventId': 'w18-1', 'study': study, 'duration': duration, 'railDuration': rail_duration, 'files': files})
    score_dir = ROOT / 'docs/preproduction/cinematic-editorial-audio'
    score = json.loads((score_dir / 'manifest.json').read_text())['scores']['w18-1']
    mix = score['files']['mix']
    file = score_dir / mix['file']
    if sha(file) != mix['sha256'] or score['durationSeconds'] != sum(s['duration'] for s in shots):
        raise ValueError('Score timing or hash mismatch')
    audio = {'path': str(file.relative_to(ROOT)), 'sha256': mix['sha256']}
    return {'title': 'Valley to throne', 'audio': audio, 'eventId': 'w18-1', 'status': 'HOLD_EDITORIAL_PROPOSAL',
            'transition': 'cut', 'reason': 'Separate exterior and ceremonial interior',
            'shots': shots}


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
