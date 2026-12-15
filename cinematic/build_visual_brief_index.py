#!/usr/bin/env python3
"""Compile validated private direction proposals for the director's desk."""
import argparse
import json
from pathlib import Path
from validate_visual_briefs import validate

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'docs/preproduction/CINEMATIC_VISUAL_BRIEFS.json'


def build(root=ROOT):
    contracts = json.loads((root / 'data/R15_scene_contracts.json').read_text())
    queue = json.loads((root / 'docs/preproduction/CINEMATIC_ART_QUEUE.json').read_text())
    paths = [root / 'cinematic/next_visual_briefs.json']
    paths.extend(sorted((root / 'cinematic').glob('visual_briefs_batch_*.json')))
    events = {}
    for path in paths:
        doc = json.loads(path.read_text())
        errors = validate(doc, contracts, queue)
        if errors:
            raise ValueError(f'{path.name}: ' + '; '.join(errors[:5]))
        for row in doc['events']:
            key = row['eventId']
            if key in events:
                raise ValueError(f'Duplicate brief across batches: {key}')
            events[key] = row
    holds_file = root / 'cinematic/visual_brief_qa_holds.json'
    if holds_file.exists():
        holds = json.loads(holds_file.read_text())['holds']
        for hold in holds:
            row = events.get(hold['eventId'])
            if not row or row['status'] != 'MANUAL_REVIEW':
                raise ValueError(f"Unresolved semantic QA hold: {hold['eventId']}")
    ordered_ids = [job['eventId'] for job in queue['jobs']]
    if len(ordered_ids) != len(set(ordered_ids)):
        raise ValueError('Duplicate queue IDs')
    positions = {key: i for i, key in enumerate(ordered_ids)}
    last = max((positions[key] for key in events), default=-1)
    missing = [key for key in ordered_ids[:last + 1] if key not in events]
    if missing:
        raise ValueError(f'Brief coverage has gaps before queue position {last}: {missing[:5]}')
    ordered = {key: events[key] for key in ordered_ids if key in events}
    counts = {'queue': len(ordered_ids), 'covered': len(ordered),
              'directionProposals': sum(r['status'] == 'DIRECTION_PROPOSAL' for r in ordered.values()),
              'manualReview': sum(r['status'] == 'MANUAL_REVIEW' for r in ordered.values())}
    return {'version': 1, 'approval': 'PRIVATE_PROPOSALS_ONLY', 'counts': counts, 'events': ordered}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    try:
        data = build()
        rendered = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
        if args.check:
            if not OUTPUT.exists() or OUTPUT.read_text() != rendered:
                raise ValueError('Visual brief index missing or stale')
        else:
            OUTPUT.write_text(rendered)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f'Brief index failed: {exc}\n')
    print(f"{len(data['events'])} private briefs")


if __name__ == '__main__':
    main()
