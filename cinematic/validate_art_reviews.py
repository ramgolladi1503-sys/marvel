"""Check the source links in independent Markdown review notes."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'docs/preproduction'
ROW = re.compile(r'^\| (w[^ ,|]+)(?:, p\. \d+)? \|.*?\x60(docs/preproduction/cinematic-art/[^\x60]+)\x60(?:<br>| \| )\x60([a-f0-9]{64})\x60')


def validate():
    index = json.loads((BASE / 'CINEMATIC_INDEX.json').read_text())['events']
    policy = json.loads((ROOT / 'cinematic/art_policy.json').read_text())
    files = [BASE / 'NEXT_ART_REVIEW.md', *sorted(BASE.glob('ART_REVIEW_*.md'))]
    seen, duplicates, rows = set(), [], 0
    for file in files:
        for line in file.read_text().splitlines():
            if not line.startswith('| w'):
                continue
            match = ROW.match(line)
            if not match:
                raise ValueError('Malformed review row in ' + file.name)
            event, name, sha = match.groups()
            path = (ROOT / name).resolve()
            if (not path.is_relative_to(ROOT) or name in policy['blockedPaths']
                    or sha in policy['blockedSha256']):
                raise ValueError('Blocked review: ' + event)
            if not any(a['image'] == name and a['sha256'] == sha and a.get('flagReview') == 'PASS'
                       for a in index[event]['art']):
                raise ValueError('Index mismatch: ' + event)
            with path.open('rb') as source:
                if hashlib.file_digest(source, 'sha256').hexdigest() != sha:
                    raise ValueError('Hash mismatch: ' + event)
            key = (event, sha)
            if key in seen:
                duplicates.append({'eventId': event, 'file': file.name})
            seen.add(key)
            rows += 1
    eligible = {(event, a['sha256']): a['image'] for event, entry in index.items()
                for a in entry.get('art', [])
                if a.get('status') == 'HOLD_SOURCE_FIDELITY_REVIEW'
                and a.get('flagReview') == 'PASS'
                and a['image'] not in policy['blockedPaths']
                and a['sha256'] not in policy['blockedSha256']}
    remaining = [{'eventId': event, 'sha256': sha, 'image': eligible[event, sha]}
                 for event, sha in sorted(set(eligible) - seen)]
    return {'rows': rows, 'uniqueEventImages': len(seen),
            'eligibleHeldEventImages': len(eligible), 'unreviewedEventImages': remaining,
            'duplicates': duplicates,
            'approval': 'NONE', 'scope': 'Source linkage only. Visual judgments require review.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--list-unreviewed', action='store_true')
    args = parser.parse_args()
    report = validate()
    if not args.list_unreviewed:
        report['unreviewedEventImageCount'] = len(report.pop('unreviewedEventImages'))
    print(json.dumps(report, indent=2))
