"""Audit stored event WebGL evidence without treating captures as visual approval."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'docs/preproduction'
OUT = BASE / 'WEBGL_EVENT_FRAME_AUDIT.json'


def read(path):
    return json.loads(path.read_text())


def local_file(name):
    path = (ROOT / name).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError('Missing or unsafe file: ' + name)
    return path


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def build():
    contracts = read(ROOT / 'data/R15_scene_contracts.json')
    scenes = read(ROOT / 'previs/scenes.json')
    rows = []
    seen = set()
    for manifest in sorted((BASE / 'events').glob('*/manifest.json')):
        data = read(manifest)
        eid = data['eventId']
        if eid in seen or eid not in contracts:
            raise ValueError('Duplicate or unknown event: ' + eid)
        seen.add(eid)
        source = contracts[eid]['source']
        if data.get('sourceDetail') != source.get('source_detail'):
            raise ValueError('Source detail mismatch: ' + eid)
        asset = data['asset']
        scene_key = data.get('sceneKey') or asset['id']
        if scene_key not in scenes or scenes[scene_key].get('assetId', asset['id']) != asset['id']:
            raise ValueError('Scene and asset mismatch: ' + eid)
        asset_file = local_file(asset['file'])
        with asset_file.open('rb') as stream:
            if stream.read(4) != b'glTF':
                raise ValueError('Not a GLB: ' + asset['file'])
        if sha(asset_file) != asset['sha256']:
            raise ValueError('Asset digest mismatch: ' + eid)
        panels = data.get('panels', [])
        if [p['slot'] for p in panels] != [1, 2, 3]:
            raise ValueError('Expected three ordered slots: ' + eid)
        frames = []
        for panel in panels:
            name = panel['frame']
            path = (manifest.parent / name).resolve()
            if not path.is_relative_to(manifest.parent.resolve()) or not path.is_file():
                raise ValueError('Unsafe frame: ' + eid)
            with path.open('rb') as stream:
                if stream.read(8) != b'\x89PNG\r\n\x1a\n':
                    raise ValueError('Not a PNG: ' + str(path))
            if sha(path) != panel['sha256']:
                raise ValueError('Frame digest mismatch: ' + eid)
            evidence = panel['evidence']
            if (evidence.get('id') != asset['id'] or evidence.get('glError') != 0
                    or evidence.get('drawElements', 0) <= 0
                    or evidence.get('triangles', 0) <= 0
                    or evidence.get('nonclearPixels', 0) <= 100):
                raise ValueError('Insufficient stored WebGL evidence: ' + eid)
            frames.append({'slot': panel['slot'], 'file': str(path.relative_to(ROOT)),
                           'sha256': panel['sha256'], 'eye': evidence.get('eye'),
                           'drawElements': evidence['drawElements'],
                           'triangles': evidence['triangles'],
                           'nonclearPixels': evidence['nonclearPixels'],
                           'renderer': evidence.get('renderer')})
        rows.append({'eventId': eid, 'sourcePage': source.get('source_page'),
                     'manifest': str(manifest.relative_to(ROOT)),
                     'asset': asset['file'], 'assetSha256': asset['sha256'], 'sceneKey': scene_key,
                     'frames': frames, 'distinctRecordedEyes': len({tuple(f['eye'] or []) for f in frames}),
                     'creativeApproval': 'NONE', 'runtimeReplay': 'NOT_RUN_BY_THIS_AUDIT'})
    return {'scope': 'Stored capture integrity and recorded draw evidence only. Does not rerun WebGL, establish exact staging or approve art.',
            'sourceEvents': len(contracts), 'requiredPanelSlots': len(contracts) * 3,
            'eventsWithStoredEvidence': len(rows), 'storedFrameSlots': sum(len(r['frames']) for r in rows),
            'eventsWithoutStoredEvidence': len(contracts) - len(rows),
            'approvedPanels': 0, 'events': rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = build()
    content = json.dumps(result, indent=2, ensure_ascii=False) + '\n'
    if args.check:
        if not OUT.exists() or OUT.read_text() != content:
            raise SystemExit('WebGL event audit is stale')
    else:
        OUT.write_text(content)
    print(f"PASS: {result['eventsWithStoredEvidence']} stored events, {result['storedFrameSlots']} frame slots, 0 approvals")


if __name__ == '__main__':
    main()
