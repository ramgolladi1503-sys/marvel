"""Compile private, source-linked timing and score cues for story review."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'docs/preproduction'
OUTPUT = BASE / 'CINEMATIC_STORY_CUT_CUES.json'


def build(base=BASE):
    index = json.loads((base / 'CINEMATIC_INDEX.json').read_text())
    director = json.loads((base / 'CINEMATIC_DIRECTOR.json').read_text())
    rows, hashes = {}, {}
    for path in director['paths']:
        for scene in path['recap'] + path['observations']:
            eid = scene['id']
            if eid in rows or eid not in index['events']:
                raise ValueError('Duplicate or unknown scene: ' + eid)
            score = scene['sound']['file']
            file = (base / score).resolve()
            if (not score.startswith('cinematic-audio/') or not file.is_relative_to(base.resolve())
                    or not file.is_file() or file.suffix != '.wav'):
                raise ValueError('Invalid score: ' + eid)
            if score not in hashes:
                with file.open('rb') as stream:
                    hashes[score] = hashlib.file_digest(stream, 'sha256').hexdigest()
            duration = scene['durationSeconds']
            opening = scene['opening']['time']
            progression = scene['progression']['time']
            ending = scene['ending']['time']
            if not (0 == opening[0] <= opening[1] == progression[0] <= progression[1]
                    == ending[0] <= ending[1] == duration):
                raise ValueError('Invalid timing: ' + eid)
            rows[eid] = {'score': score, 'scoreSha256': hashes[score],
                         'durationSeconds': duration, 'opening': opening,
                         'progression': progression, 'ending': ending,
                         'status': 'PRIVATE_PROPOSAL'}
    if set(rows) != set(index['events']):
        raise ValueError('Incomplete scene coverage')
    return {'version': 1, 'mode': 'PRIVATE_STORY_CUES', 'events': rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    rendered = json.dumps(build(), indent=2) + '\n'
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text() != rendered:
            parser.exit(1, 'Story cue index missing or stale\n')
    else:
        OUTPUT.write_text(rendered)
    print('PASS: source-linked story cues')


if __name__ == '__main__':
    main()
