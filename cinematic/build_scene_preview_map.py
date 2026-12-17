"""Index held spatial previews using safe title metadata only."""
import argparse, hashlib, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'cinematic/scene-preview-map.json'


def build():
    paths = ['studies/index.json', 'data/R15_scene_contracts.json', 'cinematic/blocked-scenes.json']
    raw = [(ROOT / p).read_bytes() for p in paths]
    studies, contracts, blocked = [json.loads(b) for b in raw]
    result = {}
    for study in studies['studies']:
        event = study['eventId']
        if study.get('supersededBy') or event in blocked:
            continue
        source = contracts[event]['source']
        if event in result:
            raise ValueError('Ambiguous study ' + event)
        camera = 'studies/' + study['id'] + '/camera.json'
        if not (ROOT / camera).is_file():
            camera = 'studies/camera_contracts.json'
        states = None
        if event == 'w4-9' and (ROOT / 'studies' / study['id'] / 'states.json').is_file():
            states = ['Intact crossing', 'Severed crossing']
        elif event == 'w14-s7' and (ROOT / 'studies' / study['id'] / 'states.json').is_file():
            states = ['Rebuilt street', 'Street reassembling']
        result[event] = {'unit': source['unit'], 'title': source['title'], 'study': study['id'],
                         'camera': camera, 'states': states}
    return {'sources': {p: hashlib.sha256(b).hexdigest() for p, b in zip(paths, raw)}, 'events': result}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    text = json.dumps(build(), indent=2) + '\n'
    if args.check:
        if OUT.read_text() != text:
            raise SystemExit('Scene preview map is stale')
    else:
        OUT.write_text(text)
    print('PASS scene preview map')
