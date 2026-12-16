"""Verify responsive composition captures and index their local review routes."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'docs/preproduction'
OUT = BASE / 'SCREEN_COMPOSITION_INDEX.json'


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def build():
    contracts = json.loads((BASE / 'SCREEN_CONTRACTS.json').read_text())
    valid = {str(s['id']).zfill(2) for s in contracts}
    rows = {}
    modules = {}
    for path in sorted(BASE.glob('screen-composition-*/manifest.json')):
        manifest = json.loads(path.read_text())
        name = path.parent.name
        module = ROOT / 'cinematic' / name / 'index.html'
        if not module.is_file():
            raise ValueError('Missing review module: ' + name)
        modules[name] = {'manifestSha256': digest(path), 'files': {
            f.name: digest(f) for f in sorted(module.parent.iterdir())
            if f.is_file() and f.suffix in ('.html', '.js', '.css', '.json')
        }}
        for capture in manifest['captures']:
            screen = str(capture.get('screen') or manifest.get('screen')).zfill(2)
            device = capture['device']
            if screen not in valid or device not in ('desktop', 'mobile'):
                raise ValueError('Unknown screen or device')
            path_image = (path.parent / capture['file']).resolve()
            if not path_image.is_relative_to(path.parent.resolve()) or digest(path_image) != capture['sha256']:
                raise ValueError('Invalid capture: ' + str(path_image))
            with path_image.open('rb') as stream:
                header = stream.read(24)
            if header[:8] != b'\x89PNG\r\n\x1a\n':
                raise ValueError('Invalid PNG')
            width, height = struct.unpack('>II', header[16:24])
            if width != capture['viewport'][0] or height < capture['viewport'][1]:
                raise ValueError('Capture dimensions mismatch: ' + str(path_image))
            item = rows.setdefault(screen, {'screen': screen, 'status': 'HELD',
                    'review': 'cinematic/' + name + '/index.html?screen=' + screen,
                    'manifest': str(path.relative_to(ROOT)), 'captures': {}})
            if item['manifest'] != str(path.relative_to(ROOT)) or device in item['captures']:
                raise ValueError('Duplicate composition: ' + screen)
            item['captures'][device] = {'file': str(path_image.relative_to(ROOT)),
                  'sha256': capture['sha256'], 'viewport': capture['viewport']}
    if any(set(r['captures']) != {'desktop', 'mobile'} for r in rows.values()):
        raise ValueError('Incomplete device pair')
    return {'scope': 'Additional held compositions. Captures verify UI studies only.',
            'requiredScreens': len(valid), 'heldScreens': len(rows), 'approvedScreens': 0,
            'sourceSha256': digest(BASE / 'SCREEN_CONTRACTS.json'),
            'modules': modules, 'screens': [rows[k] for k in sorted(rows)]}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    result = build()
    text = json.dumps(result, indent=2) + '\n'
    if args.check:
        if not OUT.exists() or OUT.read_text() != text:
            raise SystemExit('Composition index stale')
    else:
        OUT.write_text(text)
    print('PASS:', result['heldScreens'], '/', result['requiredScreens'], 'held compositions')


if __name__ == '__main__':
    main()
