"""Record hashes of art explicitly marked visually reviewed in local provenance.
This records reviewer attestations. It does not inspect images automatically.
"""
from pathlib import Path
import json
from art_metadata_cache import ArtMetadataCache

root = Path(__file__).resolve().parents[1]
policy = json.loads((root / 'cinematic/art_policy.json').read_text())
blocked = set(policy['blockedSha256'])
paths = set(policy['blockedPaths'])
sealed = {}
cache = ArtMetadataCache()
for manifest in sorted((root / 'docs/preproduction/cinematic-art').rglob('provenance.json')):
    if 'diorama' not in manifest.parts:
        continue
    for row in json.loads(manifest.read_text()):
        if row.get('flagReview') != 'PASS':
            continue
        path = (manifest.parent / row['file']).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError('Invalid reviewed image path')
        relative = str(path.relative_to(root))
        digest = cache.digest(path)
        if digest in blocked or relative in paths:
            raise ValueError('Blocked image marked PASS: ' + relative)
        sealed[relative] = digest
cache.save()
(root / 'cinematic/reviewed-art.json').write_text(json.dumps(sealed, indent=2) + '\n')
print('Sealed', len(sealed), 'visually reviewed artwork files')
