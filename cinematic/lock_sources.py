"""Verify immutable handoff archives and compare working sources to extraction."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HANDOFF = ROOT / 'handoff'
REF = HANDOFF / 'reference'
OUT = ROOT / 'docs/preproduction/HANDOFF_SOURCE_LOCK.json'


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def build():
    inputs = json.loads((HANDOFF / 'INPUTS.json').read_text())['archives']
    archives = []
    for item in inputs:
        path = HANDOFF / item['file']
        actual = digest(path)
        if actual != item['sha256']:
            raise ValueError('Archive mismatch: ' + item['id'])
        archives.append({'id': item['id'], 'file': item['file'], 'sha256': actual})
    pairs = [
        ('data/R15_scene_contracts.json', 'Loreverse_R7_R16/data/R15_scene_contracts.json'),
        ('data/source_atlas.json', 'Loreverse_R7_R16/data/source_atlas.json'),
        ('data/r6_shooting_registry.json', 'Loreverse_R6_Shooting/shooting_registry.json'),
    ]
    sources = []
    for working, reference in pairs:
        actual = digest(ROOT / working)
        if actual != digest(REF / reference):
            raise ValueError('Source mismatch: ' + working)
        sources.append({'working': working, 'reference': reference, 'sha256': actual})
    models = []
    original = REF / 'Loreverse_R7_R16/models'
    for path in sorted(original.glob('*.glb')):
        working = ROOT / 'models' / path.name
        sha = digest(path)
        models.append({'file': 'models/' + path.name, 'sourceSha256': sha,
                       'workingMatch': working.is_file() and digest(working) == sha})
    if len(models) != 86:
        raise ValueError('Unexpected inherited model count')
    references = [{'file': 'loreverse/concept/' + name, 'sha256': digest(REF / 'loreverse/concept' / name)}
                  for name in ('floating-worlds.png', 'gateways.png', 'asgard.png')]
    return {'status': 'SOURCE_ARCHIVES_VERIFIED', 'archives': archives, 'sources': sources,
            'creativeReferences': references,
            'inheritedModels': models, 'visualApproval': 'NONE',
            'scope': 'Archive integrity and byte comparison only. Model fidelity remains unverified.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    data = build()
    text = json.dumps(data, indent=2) + '\n'
    if args.check:
        if not OUT.is_file() or OUT.read_text() != text:
            raise SystemExit('Source lock is stale')
    else:
        OUT.write_text(text)
    print('PASS', len(data['archives']), 'archives,', len(data['sources']), 'sources,',
          sum(m['workingMatch'] for m in data['inheritedModels']), 'matching models')


if __name__ == '__main__':
    main()
