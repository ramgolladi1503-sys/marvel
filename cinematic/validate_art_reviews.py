"""Check the source links in independent Markdown review notes."""
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'docs/preproduction'
ROW = re.compile(r'^\| (w[^ |]+) \|.*?\x60(docs/preproduction/cinematic-art/[^\x60]+)\x60 \| \x60([a-f0-9]{64})\x60 \|')


def validate():
    index = json.loads((BASE / 'CINEMATIC_INDEX.json').read_text())['events']
    policy = json.loads((ROOT / 'cinematic/art_policy.json').read_text())
    files = [BASE / 'NEXT_ART_REVIEW.md', *sorted(BASE.glob('ART_REVIEW_BATCH_*.md'))]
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
    return {'rows': rows, 'uniqueEventImages': len(seen), 'duplicates': duplicates,
            'approval': 'NONE', 'scope': 'Source linkage only. Visual judgments require review.'}


if __name__ == '__main__':
    print(json.dumps(validate(), indent=2))
