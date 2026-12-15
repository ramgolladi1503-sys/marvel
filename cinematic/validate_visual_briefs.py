"""Validate private visual direction briefs against source and queue, without writes."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ('beat', 'composition', 'camera', 'interaction')


def validate(briefs, contracts, queue):
    errors = []
    if not isinstance(briefs, dict) or briefs.get('version') != 1:
        return ['Unsupported brief document version']
    events = briefs.get('events')
    if not isinstance(events, list) or not events:
        return ['Events must be a nonempty list']
    if not isinstance(contracts, dict) or not isinstance(queue, dict):
        return ['Invalid source or queue document']
    jobs = queue.get('jobs')
    if not isinstance(jobs, list):
        return ['Queue jobs must be a list']
    positions = {}
    for i, job in enumerate(jobs):
        if not isinstance(job, dict) or not isinstance(job.get('eventId'), str):
            errors.append(f'Invalid queue entry at {i}')
            continue
        key = job['eventId']
        if key in positions:
            errors.append(f'Duplicate queue ID: {key}')
        positions[key] = i
    seen = set()
    previous = -1
    for i, event in enumerate(events):
        if not isinstance(event, dict):
            errors.append(f'Invalid event at {i}')
            continue
        key = event.get('eventId')
        if not isinstance(key, str) or not key:
            errors.append(f'Invalid event ID at {i}')
            continue
        if key in seen:
            errors.append(f'Duplicate brief ID: {key}')
        seen.add(key)
        if key not in positions:
            errors.append(f'ID absent from queue: {key}')
        else:
            pos = positions[key]
            if pos <= previous:
                errors.append(f'Queue order mismatch: {key}')
            previous = pos
        contract = contracts.get(key)
        source = contract.get('source') if isinstance(contract, dict) else None
        if not isinstance(source, dict) or not isinstance(source.get('source_detail'), str):
            errors.append(f'Missing source detail: {key}')
        else:
            digest = hashlib.sha256(source['source_detail'].encode()).hexdigest()
            if event.get('sourceDetailSha256') != digest:
                errors.append(f'Source digest mismatch: {key}')
            if event.get('sourcePage') != source.get('source_page'):
                errors.append(f'Source page mismatch: {key}')
        status = event.get('status')
        reason = event.get('soundOrReviewReason')
        if not isinstance(reason, str) or not reason.strip():
            errors.append(f'Missing sound or review reason: {key}')
        if status == 'DIRECTION_PROPOSAL':
            for field in FIELDS:
                value = event.get(field)
                if not isinstance(value, str) or not value.strip():
                    errors.append(f'Missing {field}: {key}')
        elif status == 'MANUAL_REVIEW':
            for field in FIELDS:
                if field not in event or event[field] is not None:
                    errors.append(f'Manual review must leave {field} unset: {key}')
        else:
            errors.append(f'Unknown status: {key}')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--briefs', type=Path, default=ROOT / 'cinematic/next_visual_briefs.json')
    parser.add_argument('--contracts', type=Path, default=ROOT / 'data/R15_scene_contracts.json')
    parser.add_argument('--queue', type=Path, default=ROOT / 'docs/preproduction/CINEMATIC_ART_QUEUE.json')
    args = parser.parse_args()
    try:
        docs = [json.loads(path.read_text()) for path in (args.briefs, args.contracts, args.queue)]
    except (OSError, ValueError) as exc:
        parser.exit(1, f'Input error: {exc}\n')
    errors = validate(*docs)
    if errors:
        parser.exit(1, '\n'.join(errors) + '\n')
    print(f"PASS: {len(docs[0]['events'])} source-bound briefs")


if __name__ == '__main__':
    main()
