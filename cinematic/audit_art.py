"""Mechanical artwork audit. Cached analysis never grants visual approval."""
from pathlib import Path
from collections import Counter
import argparse
import json
from art_analysis_cache import AnalysisCache

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--no-cache', action='store_true', help='Decode every image again')
args = parser.parse_args()
out = root / 'docs/preproduction/cinematic-qa'
seals = json.loads((root / 'cinematic/reviewed-art.json').read_text())
policy = json.loads((root / 'cinematic/art_policy.json').read_text())
sizes, hashes, fingerprints, failures = Counter(), {}, [], []
hits = 0
cache = AnalysisCache(None if args.no_cache else root / ".cache/loreverse/art-analysis.json")
for name, expected in seals.items():
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        failures.append({'image': name, 'reason': 'MISSING_OR_OUTSIDE'})
        continue
    if expected in policy['blockedSha256'] or name in policy['blockedPaths']:
        failures.append({'image': name, 'reason': 'HASH_OR_POLICY'})
        continue
    try:
        row, hit = cache.analyze(path, expected)
    except (OSError, ValueError, SyntaxError) as exc:
        failures.append({'image': name, 'reason': type(exc).__name__})
        continue
    hits += int(hit)
    hashes.setdefault(expected, []).append(name)
    sizes[f"{row['width']}×{row['height']}"] += 1
    fingerprints.append((name, row['fingerprint']))
cache.save()
near = []
for i, (name, fingerprint) in enumerate(fingerprints):
    for other, otherprint in fingerprints[i+1:]:
        distance = (fingerprint ^ otherprint).bit_count()
        if distance <= 4:
            near.append({'a': name, 'b': other, 'distance': distance})
result = {
    'status': 'FAIL' if failures else 'PASS',
    'scope': 'File integrity, native dimensions and approximate duplicate detection',
    'reviewedFiles': len(seals), 'nativeDimensions': dict(sizes),
    'exactDuplicates': [names for names in hashes.values() if len(names) > 1],
    'possibleNearDuplicates': near, 'failures': failures,
    'limitations': ['Perceptual hashes cannot establish visual fidelity or flag absence.',
                    'Native dimensions are reported without claiming 8K detail.',
                    'Source hashes and blocked policy are checked on every run. Use --no-cache for independent decoding.']
}
out.mkdir(parents=True, exist_ok=True)
(out / 'art-audit.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'status': result['status'], 'reviewedFiles': len(seals), 'cacheHits': hits}, indent=2))
if failures:
    raise SystemExit(1)
