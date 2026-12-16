"""Index private source-specific studies and verify their local evidence files."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'studies'
OUTPUT = BASE / 'index.json'


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_text())


def glb_stats(path):
    with path.open('rb') as stream:
        magic, version, size = struct.unpack('<4sII', stream.read(12))
        if magic != b'glTF' or version != 2 or size != path.stat().st_size:
            raise ValueError('Invalid GLB header: ' + str(path))
        length, kind = struct.unpack('<II', stream.read(8))
        if kind != 0x4E4F534A:
            raise ValueError('Missing GLB JSON chunk: ' + str(path))
        data = json.loads(stream.read(length))
    primitives = [p for m in data.get('meshes', []) for p in m['primitives']]
    triangles = sum(data['accessors'][p.get('indices', p['attributes']['POSITION'])]['count'] // 3
                    for p in primitives if p.get('mode', 4) == 4)
    if not primitives or not triangles:
        raise ValueError('Empty GLB geometry: ' + str(path))
    return {'primitives': len(primitives), 'triangles': triangles,
            'embeddedImages': sum('bufferView' in i for i in data.get('images', [])),
            'normalMappedMaterials': sum('normalTexture' in m for m in data.get('materials', []))}


def build():
    contracts = read(ROOT / 'data/R15_scene_contracts.json')
    rows = []
    for folder in sorted(BASE.iterdir()):
        if not folder.is_dir() or not (folder / 'source.json').is_file():
            continue
        source = read(folder / 'source.json')
        eid = source['eventId']
        if eid not in contracts or source['source'] != contracts[eid]:
            raise ValueError('Source mismatch: ' + folder.name)
        evidence = read(folder / 'webgl-evidence.json')
        for phase in ('initial', 'duringPlayback'):
            frame = evidence[phase]
            if (frame['drawCalls'] <= 0 or frame['triangles'] <= 0 or
                    frame['visiblePixels'] <= 100 or frame['glError'] != 0):
                raise ValueError('Invalid stored draw evidence: ' + folder.name)
        if not evidence.get('cameraMoved') or evidence['initial']['eye'] == evidence['duringPlayback']['eye']:
            raise ValueError('No recorded camera movement: ' + folder.name)
        files = {}
        editable = sorted(p.name for p in folder.glob('*.blend'))
        exports = sorted(p.name for p in folder.glob('*.glb') if p.name != 'webgl.glb')
        if not editable or not list(folder.glob('*.glb')):
            raise ValueError('Missing editable model or GLB: ' + folder.name)
        required = ['source.json', 'build.py', 'webgl.glb', 'webgl.json', 'preview.png',
                    'webgl-screenshot.png', 'webgl-evidence.json', 'view.html', 'view.js', 'capture.py']
        optional = [name for name in ('export.py', 'camera.json') if (folder / name).is_file()]
        capture = folder / 'captures' / folder.name / 'manifest.json'
        if capture.is_file():
            record = read(capture)
            if record['eventId'] != eid or record['study'] != folder.name:
                raise ValueError('Capture identity mismatch: ' + folder.name)
            for name, field in [('source.json','sourceSha256'), ('webgl.glb','glbSha256'),
                                ('view.js','viewerSha256'), ('camera.json','cameraContractSha256')]:
                if digest(folder / name) != record[field]:
                    raise ValueError('Stale capture: ' + str(folder / name))
            optional.append(str(capture.relative_to(folder)))
            for frame in record['frames']:
                file = capture.parent / frame['file']
                if not file.resolve().is_relative_to(capture.parent.resolve()) or digest(file) != frame['sha256']:
                    raise ValueError('Invalid capture frame: ' + str(file))
                evidence = frame['evidence']
                if evidence['glError'] or min(evidence['drawCalls'], evidence['triangles'], evidence['visiblePixels']) <= 0:
                    raise ValueError('Invalid capture evidence: ' + str(file))
                optional.append(str(file.relative_to(folder)))
        state_file = folder / 'states.json'
        if state_file.is_file():
            states = read(state_file)
            if states['eventId'] != eid:
                raise ValueError('State source mismatch: ' + folder.name)
            optional.append('states.json')
            for state in states['states']:
                file = folder / state['file']
                if not file.resolve().is_relative_to(folder.resolve()) or digest(file) != state['sha256']:
                    raise ValueError('Invalid state asset: ' + str(file))
                if file.name not in optional:
                    optional.append(file.name)
        textures = [str(p.relative_to(folder)) for p in sorted((folder / 'textures').glob('*.png'))]
        for name in required + editable + exports + optional + textures:
            path = folder / name
            if not path.is_file():
                raise ValueError('Missing study file: ' + str(path))
            if path.suffix == '.glb':
                with path.open('rb') as stream:
                    if stream.read(4) != b'glTF':
                        raise ValueError('Invalid GLB: ' + str(path))
            files[name] = {'sha256': digest(path), 'bytes': path.stat().st_size}
        rows.append({'id': folder.name, 'eventId': eid, 'status': 'HOLD',
                     'limitations': source['limitations'], 'webglGeometry': glb_stats(folder / 'webgl.glb'), 'files': files})
    revisions = read(BASE / 'revisions.json')
    interactions = read(BASE / 'interaction_contracts.json')
    by_id = {r['id']: r for r in rows}
    for old, new in revisions.items():
        if old not in by_id or new not in by_id or by_id[old]['eventId'] != by_id[new]['eventId']:
            raise ValueError('Invalid revision link: ' + old)
        visited, cursor = set(), old
        while cursor in revisions:
            if cursor in visited:
                raise ValueError('Revision cycle: ' + old)
            visited.add(cursor)
            cursor = revisions[cursor]
        by_id[old]['supersededBy'] = new
    for row in rows:
        row['interactionAvailable'] = row['id'] in interactions
    return {'scope': 'Additional private studies. Hashes bind local files at indexing time. Stored browser evidence is not rerun by this index.',
            'studyRevisions': len(rows), 'uniqueEvents': len({r['eventId'] for r in rows}),
            'approved': 0, 'sharedFiles': {name: digest(BASE / name) for name in
                ('interaction.js', 'interaction_contracts.json', 'camera_contracts.json', 'revisions.json')}, 'studies': rows}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    result = build()
    text = json.dumps(result, indent=2, ensure_ascii=False) + '\n'
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text() != text:
            raise SystemExit('Study index is stale')
    else:
        OUTPUT.write_text(text)
    print('PASS:', result['studyRevisions'], 'study revisions,', result['uniqueEvents'], 'events')


if __name__ == '__main__':
    main()
