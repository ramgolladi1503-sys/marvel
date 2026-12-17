"""Rebuild explicit source and held checkpoint coverage without approval claims."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRE = ROOT / 'docs/preproduction'


def build():
    contracts = json.loads((ROOT / 'data/R15_scene_contracts.json').read_text())
    index = json.loads((PRE / 'CHECKPOINT_REVIEW_INDEX.json').read_text())
    records = index['records']
    ids = [r['id'] for r in records]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate checkpoint scene')
    if any(eid not in contracts for eid in ids):
        raise ValueError('Checkpoint scene absent from R15 contract')
    provisional = [eid for eid, row in contracts.items()
                   if row['source'].get('visible_set_policy', '').startswith('Provisional study')]
    if len(contracts) != 2139 or len(provisional) != 425:
        raise ValueError('Unexpected locked source scope')
    if not set(ids).issubset(provisional):
        raise ValueError('A playable scene is outside provisional source scope')
    excluded = json.loads((ROOT / 'cinematic/blocked-scenes.json').read_text())
    nav = json.loads((PRE / 'qa/SCREEN_NAVIGATION_BROWSER.json').read_text())
    results = nav['results']
    nav_ok = (len(results) == 214 and all(r.get('status') == 'PASS' and
              r.get('destinationLoaded') for r in results))
    report = {
        'status': 'HOLD',
        'founderApproval': 'PENDING',
        'source': {'R15Events': len(contracts), 'provisionalSceneEvents': len(provisional)},
        'checkpointStudies': {
            'playableHeld': len(records),
            'provisionalWithoutStudy': len(provisional) - len(records),
            'excludedOtherSourcePolicy': len(index.get('excluded', [])),
            'productionApproved': 0,
            'reviewIndex': 'CHECKPOINT_REVIEW_INDEX.json'
        },
        'reviewShellNavigation': {
            'declaredEdges': 107,
            'desktopAndMobileChecks': len(results),
            'passedChecks': sum(r.get('status') == 'PASS' and r.get('destinationLoaded') for r in results),
            'allDestinationsLoaded': nav_ok,
            'evidence': 'qa/SCREEN_NAVIGATION_BROWSER.json',
            'productionEdgesCertified': 0
        },
        'blockedSourceIDs': len(excluded),
        'limitations': [
            'Checkpoint studies are interpretive 2D compositions and do not establish character likeness, canonical location, rights or approval.',
            'Framing motion uses crops of still images and is not spatial camera movement.',
            'Review-shell navigation does not certify production application routes.',
            'Genuine event-level WebGL coverage, independent visual approval and founder approval remain incomplete.'
        ]
    }
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    path = PRE / 'CHECKPOINT_COVERAGE.json'
    data = json.dumps(build(), indent=2) + '\n'
    if args.check:
        if not path.is_file() or path.read_text() != data:
            raise SystemExit('Checkpoint coverage report is stale')
    else:
        path.write_text(data)
    print('Checkpoint coverage verified' if args.check else 'Checkpoint coverage written')


if __name__ == '__main__':
    main()
