"""Write per-title relationship metadata without plot summaries."""
import argparse, hashlib, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'cinematic/scene-links'
SOURCE = ROOT / 'data/R15_scene_contracts.json'


def build():
    raw = SOURCE.read_bytes()
    contracts = json.loads(raw)
    groups = {}
    for event, record in contracts.items():
        source = record['source']
        links = []
        for link in source.get('source_links', []):
            target, gate = link.get('target'), link.get('gate')
            dest = contracts.get(target, {}).get('source', {})
            valid = (bool(dest) and link.get('target_unit') == dest.get('unit')
                     and link.get('target_title') == dest.get('title')
                     and gate in ('current_title_permission', 'independent_title_permission')
                     and (gate != 'current_title_permission' or dest.get('unit') == source['unit']))
            links.append({'target': target, 'unit': link.get('target_unit'), 'title': link.get('target_title'),
                          'relationship': link.get('relationship'), 'gate': gate,
                          'status': 'AVAILABLE' if valid else 'HOLD'})
        groups.setdefault(source['unit'], {})[event] = links
    return hashlib.sha256(raw).hexdigest(), groups


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    digest, groups = build()
    expected = {}
    for unit, events in groups.items():
        if not re.fullmatch(r'[a-z][a-z0-9]*(?:\.[0-9]+)*', unit):
            raise ValueError('Invalid unit ' + unit)
        expected[unit + '.json'] = json.dumps({'unit': unit, 'sourceSha256': digest, 'events': events},
                                              indent=2) + '\n'
    if args.check:
        actual = {p.name: p.read_text() for p in OUT.glob('*.json')}
        if actual != expected:
            raise SystemExit('Scene links are stale')
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        for name, text in expected.items():
            (OUT / name).write_text(text)
    print('PASS', len(groups), 'source title link sets')


if __name__ == '__main__':
    main()
