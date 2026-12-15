"""Read-only artwork review gate. Never authorizes production release."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def evaluate(root):
    root = root.resolve()
    index = json.loads((root / 'docs/preproduction/CINEMATIC_INDEX.json').read_text())
    policy = json.loads((root / 'cinematic/art_policy.json').read_text())
    blocked_paths = set(policy['blockedPaths'])
    blocked_hashes = set(policy['blockedSha256'])
    decisions = {}
    log = root / 'docs/preproduction/cinematic-qa/review-decisions.jsonl'
    if log.exists():
        for line in log.read_text(encoding='utf-8').splitlines():
            row = json.loads(line)
            if (row.get('effect') != 'RECOMMENDATION_ONLY_NO_PROMOTION'
                or row.get('decision') not in ('recommend', 'revise', 'reject')
                or not row.get('reviewer', '').strip() or not row.get('note', '').strip()):
                raise ValueError('Invalid review record')
            key = (row['eventId'], row['sha256'], row['image'])
            # The last appended record supersedes earlier recommendations.
            decisions[key] = row['decision']
    results = []
    hashes = {}
    for event, entry in index['events'].items():
        for art in entry.get('art', []):
            name, sha = art['image'], art['sha256']
            path = (root / name).resolve()
            reasons = []
            if name in blocked_paths or sha in blocked_hashes:
                reasons.append('POLICY_BLOCKED')
            if not path.is_relative_to(root) or not path.is_file():
                reasons.append('FILE_UNAVAILABLE_OR_OUTSIDE_ROOT')
            else:
                if path not in hashes:
                    with path.open('rb') as f:
                        hashes[path] = hashlib.file_digest(f, 'sha256').hexdigest()
                if hashes[path] != sha:
                    reasons.append('HASH_MISMATCH')
            if art.get('flagReview') != 'PASS':
                reasons.append('FLAG_REVIEW_REQUIRED')
            decision = decisions.get((event, sha, name))
            if decision != 'recommend':
                reasons.append('RECOMMENDATION_REQUIRED' if decision is None else 'REVIEW_' + decision.upper())
            results.append({'eventId': event, 'image': name, 'sha256': sha,
                            'state': 'HOLD' if reasons else 'READY_FOR_FOUNDER_REVIEW',
                            'reasons': reasons, 'productionReleaseAuthorized': False})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Write a local JSON report')
    args = parser.parse_args()
    rows = evaluate(ROOT)
    report = {'productionReleaseAuthorized': False, 'total': len(rows),
              'readyForFounderReview': sum(r['state'] == 'READY_FOR_FOUNDER_REVIEW' for r in rows),
              'rows': rows}
    if args.output:
        args.output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in report.items() if k != 'rows'}))


if __name__ == '__main__':
    main()
