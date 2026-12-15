"""Record private, hash-bound review recommendations. Never promote artwork."""
import argparse
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import uuid

ROOT = Path(__file__).resolve().parents[1]
DECISIONS = ('recommend', 'revise', 'reject')


def record(root, event, sha256, decision, reviewer, note):
    if decision not in DECISIONS or not reviewer.strip() or not note.strip():
        raise ValueError('Decision, reviewer and evidence note are required')
    if len(reviewer) > 120 or len(note) > 2000:
        raise ValueError('Reviewer or note exceeds the limit')
    index = json.loads((root / 'docs/preproduction/CINEMATIC_INDEX.json').read_text())
    policy = json.loads((root / 'cinematic/art_policy.json').read_text())
    entry = index['events'].get(event)
    matches = [r for r in (entry or {}).get('art', []) if r['sha256'] == sha256]
    if len(matches) != 1:
        raise ValueError('Event and hash must identify one indexed image')
    art = matches[0]
    name = art['image']
    path = (root / name).resolve()
    if (not path.is_relative_to(root.resolve()) or not path.is_file()
        or name in policy['blockedPaths'] or sha256 in policy['blockedSha256']
        or art.get('flagReview') != 'PASS'):
        raise ValueError('Image is outside the permitted review set')
    with path.open('rb') as image:
        if hashlib.file_digest(image, 'sha256').hexdigest() != sha256:
            raise ValueError('Image hash changed')
    result = {
        'id': str(uuid.uuid4()), 'atUtc': dt.datetime.now(dt.timezone.utc).isoformat(),
        'eventId': event, 'sha256': sha256, 'image': name,
        'sourcePage': entry.get('sourcePage'), 'sourceStatus': art.get('status'),
        'decision': decision, 'reviewer': reviewer.strip(), 'note': note.strip(),
        'effect': 'RECOMMENDATION_ONLY_NO_PROMOTION'
    }
    output = root / 'docs/preproduction/cinematic-qa/review-decisions.jsonl'
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('a', encoding='utf-8') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        try:
            stream.write(json.dumps(result, ensure_ascii=False) + '\n')
            stream.flush()
            os.fsync(stream.fileno())
        finally:
            fcntl.flock(stream, fcntl.LOCK_UN)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--event', required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--decision', required=True, choices=DECISIONS)
    parser.add_argument('--reviewer', required=True)
    parser.add_argument('--note', required=True)
    args = parser.parse_args()
    try:
        result = record(ROOT, args.event, args.sha256, args.decision, args.reviewer, args.note)
    except (ValueError, OSError, KeyError) as exc:
        parser.error(str(exc))
    print(json.dumps({'recorded': result['id'], 'effect': result['effect']}))


if __name__ == '__main__':
    main()
