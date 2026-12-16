"""Pin existing genuine opening-world models for the private overview."""
import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).with_name('worlds.json')
WORLDS = [
    ('asgard', 'Asgard', 'w4-9', 'asgard-w4-9-r2', [0.25, 0.62], 0.50),
    ('wakanda', 'Wakanda', 'w18-1', 'wakanda-w18-1-r2', [0.78, 0.45], 0.39),
    ('new-york', 'New York 2012', 'w6-8', 'newyork-w6-s8-r2', [0.54, 0.19], 0.23),
]


def build():
    rows = []
    for ident, title, event, study, anchor, size in WORLDS:
        file = 'studies/' + study + '/webgl.glb'
        entry = 'previs/opening-overview/arrival.html'
        source = json.loads((ROOT / 'studies' / study / 'source.json').read_text())
        if source['eventId'] != event:
            raise ValueError('Study event mismatch')
        permission = source['source']['source']['title']
        path = ROOT / file
        with path.open('rb') as f:
            magic, version, length = struct.unpack('<4sII', f.read(12))
            n, kind = struct.unpack('<II', f.read(8))
            if magic != b'glTF' or version != 2 or kind != 0x4E4F534A or length != path.stat().st_size:
                raise ValueError('Invalid GLB ' + file)
            glb = json.loads(f.read(n))
        if any(any(k in node for k in ('matrix', 'translation', 'rotation', 'scale')) for node in glb['nodes']):
            raise ValueError('Expected baked geometry ' + file)
        positions = [glb['accessors'][p['attributes']['POSITION']]
                     for mesh in glb['meshes'] for p in mesh['primitives']]
        low = [min(p['min'][i] for p in positions) for i in range(3)]
        high = [max(p['max'][i] for p in positions) for i in range(3)]
        center = [(a + b) / 2 for a, b in zip(low, high)]
        radius = sum(((b - a) / 2) ** 2 for a, b in zip(low, high)) ** .5
        with path.open('rb') as f:
            sha = hashlib.file_digest(f, 'sha256').hexdigest()
        if not (ROOT / entry).is_file() or radius <= 0:
            raise ValueError('Invalid world entry ' + ident)
        cue = 'audio/' + {'asgard': 'field_air', 'wakanda': 'lake_air', 'new-york': 'city_air'}[ident] + '.wav'
        with (ROOT / cue).open('rb') as f:
            cue_sha = hashlib.file_digest(f, 'sha256').hexdigest()
        rows.append({'id': ident, 'title': title, 'sourceEvent': event, 'file': file,
                     'sha256': sha, 'entry': entry, 'study': study, 'permissionTitle': permission, 'ambience': {'file': cue, 'sha256': cue_sha}, 'center': center, 'bounds': [low, high], 'radius': radius,
                     'anchor': anchor, 'size': size, 'status': 'HOLD'})
    return {'status': 'HOLD', 'scope': 'Private overview using provisional spatial studies', 'worlds': rows}


if __name__ == '__main__':
    OUT.write_text(json.dumps(build(), indent=2) + '\n')
