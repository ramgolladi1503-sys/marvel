"""Validate hashes and coverage of private screen-study browser captures."""
import hashlib
import json
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parents[1] / 'docs/preproduction'


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def validate(base=BASE):
    studies = json.loads((base / 'SCREEN_STUDIES.json').read_text())
    evidence = json.loads((base / 'screen-studies-qa/manifest.json').read_text())
    expected = {(s['screen'], d) for s in studies['screens'] for d in ('desktop', 'mobile')}
    actual = set()
    if evidence.get('approval') != 'NONE':
        raise ValueError('Evidence cannot authorize approval')
    for row in evidence['rows']:
        key = row['screen'], row['device']
        if key not in expected or key in actual:
            raise ValueError('Duplicate or unknown capture: ' + str(key))
        actual.add(key)
        name = f'{key[0]}-{key[1]}.png'
        if row['screenshot'] != name:
            raise ValueError('Invalid screenshot name')
        image = base / 'screen-studies-qa' / name
        board = base / 'screens' / key[0] / 'study.html'
        if sha(image) != row['sha256'] or sha(board) != row['boardSha256']:
            raise ValueError('Stale capture: ' + str(key))
        with Image.open(image) as picture:
            picture.verify()
        with Image.open(image) as picture:
            width, height = picture.size
            if width != row['viewport'][0] or height < row['viewport'][1]:
                raise ValueError('Invalid capture dimensions: ' + str(key))
    if actual != expected:
        raise ValueError('Incomplete capture coverage')
    return len(actual)


if __name__ == '__main__':
    print(f'PASS: {validate()} hash-bound private screen captures')
