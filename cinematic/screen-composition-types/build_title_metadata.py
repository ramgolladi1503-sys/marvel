"""Extract safe library metadata from the locked source atlas."""
import argparse, hashlib, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'data/source_atlas.json'
OUT = Path(__file__).with_name('title_metadata.json')


def build():
    raw = SOURCE.read_bytes()
    units = json.loads(raw)['units']
    rows = {}
    for key, unit in units.items():
        cast = unit.get('cast', '')
        kind = ('Episode' if 'tvmaze.com/episodes/' in cast else
                'Film' if 'themoviedb.org/movie/' in cast else 'Other')
        rows[key] = {'date': unit.get('date', ''), 'format': kind}
    return {'sourceSha256': hashlib.sha256(raw).hexdigest(), 'titles': rows}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    text = json.dumps(build(), indent=2) + '\n'
    if args.check:
        if OUT.read_text() != text:
            raise SystemExit('Title metadata is stale')
    else:
        OUT.write_text(text)
    print('PASS title metadata')
