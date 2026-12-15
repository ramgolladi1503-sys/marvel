"""Independent mechanical artwork audit. Visual judgment remains manual."""
from pathlib import Path
from PIL import Image
from collections import Counter
import hashlib
import json

root = Path(__file__).resolve().parents[1]
out = root / 'docs/preproduction/cinematic-qa'
seals = json.loads((root / 'cinematic/reviewed-art.json').read_text())
policy = json.loads((root / 'cinematic/art_policy.json').read_text())
sizes, hashes, fingerprints, failures = Counter(), {}, [], []
for name, expected in seals.items():
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        failures.append({'image': name, 'reason': 'MISSING_OR_OUTSIDE'})
        continue
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected or actual in policy['blockedSha256'] or name in policy['blockedPaths']:
        failures.append({'image': name, 'reason': 'HASH_OR_POLICY'})
        continue
    hashes.setdefault(actual, []).append(name)
    with Image.open(path) as image:
        image.verify()
    with Image.open(path) as image:
        sizes[f'{image.width}×{image.height}'] += 1
        gray = image.convert('L').resize((9, 8), Image.Resampling.LANCZOS)
        pixels = list(gray.get_flattened_data())
        fingerprint = sum((pixels[y*9+x] > pixels[y*9+x+1]) << (y*8+x)
                          for y in range(8) for x in range(8))
        fingerprints.append((name, fingerprint))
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
                    'Native dimensions are reported without claiming 8K detail.']
}
out.mkdir(parents=True, exist_ok=True)
(out / 'art-audit.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({k: result[k] for k in ('status', 'reviewedFiles', 'nativeDimensions')}, indent=2))
if failures:
    raise SystemExit(1)
