"""Package checkpoint-only stills for private review without promoting them."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CHECKPOINTS = ROOT.parent / 'checkpoints'
DEST = ROOT / 'docs/preproduction/held-candidates'

def read(path):
    return json.loads(path.read_text())

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def candidates(batch):
    if (batch / 'batch-review.json').is_file():
        for record in read(batch / 'batch-review.json')['records']:
            eid = record['eventId']
            folder = (batch / eid).resolve()
            if not folder.is_relative_to(batch):
                raise ValueError('Invalid candidate folder')
            meta = read(folder / 'metadata.json')
            if meta['eventId'] != eid or meta['sha256'] != record['sha256']:
                raise ValueError('Candidate metadata mismatch: ' + eid)
            yield eid, folder / 'scene.png', meta
    else:
        manifest = read(batch / 'manifest.json')
        for meta in manifest['entries']:
            yield meta['id'], batch / meta['image'], meta

def verify_package(package):
    package = package.resolve()
    if not package.is_relative_to(DEST) or not package.is_dir():
        raise ValueError('Package must be inside held-candidates')
    contracts = read(ROOT / 'data/R15_scene_contracts.json')
    blocked = read(ROOT / 'cinematic/blocked-scenes.json')
    policy = read(ROOT / 'cinematic/art_policy.json')
    seen = set()
    for row in read(package / 'manifest.json')['records']:
        eid = row['eventId']
        if eid in seen or eid in blocked or eid not in contracts:
            raise ValueError('Invalid package event: ' + eid)
        seen.add(eid)
        if row['file'] != eid + '.png':
            raise ValueError('Invalid package filename: ' + eid)
        image = (package / row['file']).resolve()
        if (not image.is_relative_to(package) or sha(image) != row['sha256']
                or row['sha256'] in policy['blockedSha256']
                or row['source'] != contracts[eid]['source']
                or row['status'] != 'CANDIDATE_REVIEW_REQUIRED' or row['approval'] != 'NONE'):
            raise ValueError('Package evidence mismatch: ' + eid)
        with Image.open(image) as picture:
            if picture.format != 'PNG' or list(picture.size) != row['dimensions']:
                raise ValueError('Package image mismatch: ' + eid)
            picture.verify()
    print('PASS package verification:', len(seen), 'unapproved candidates')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--batch', type=Path, action='append')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--verify-package', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    if args.verify_package:
        if args.batch or args.output or args.write:
            parser.error('--verify-package cannot be combined with import options')
        verify_package(args.verify_package)
        return
    if not args.batch or not args.output:
        parser.error('--batch and --output are required for packaging')
    output = args.output.resolve()
    if not output.is_relative_to(DEST) or output.exists():
        raise ValueError('Output must be a new directory under held-candidates')
    contracts = read(ROOT / 'data/R15_scene_contracts.json')
    indexed = read(ROOT / 'docs/preproduction/CINEMATIC_INDEX.json')['events']
    blocked = read(ROOT / 'cinematic/blocked-scenes.json')
    policy = read(ROOT / 'cinematic/art_policy.json')
    rows, seen = [], set()
    for requested in args.batch:
        batch = requested.resolve()
        if not batch.is_relative_to(CHECKPOINTS) or batch == CHECKPOINTS:
            raise ValueError('Batch must be inside the persistent checkpoints folder')
        for eid, requested_image, meta in candidates(batch):
            if not eid.replace('-', '').replace('.', '').replace('_', '').isalnum():
                raise ValueError('Invalid event ID')
            if eid in seen or eid in blocked or eid not in contracts:
                raise ValueError('Duplicate, blocked or unknown: ' + eid)
            seen.add(eid)
            image = requested_image.resolve()
            if not image.is_relative_to(batch):
                raise ValueError('Invalid candidate image path: ' + eid)
            digest = sha(image)
            existing = [art['sha256'] for art in indexed[eid]['art']]
            if digest in existing:
                raise ValueError('Candidate already indexed: ' + eid)
            if (meta['source'] != contracts[eid]['source']
                    or meta['sha256'] != digest or digest in policy['blockedSha256']):
                raise ValueError('Source or hash mismatch: ' + eid)
            with Image.open(image) as picture:
                if picture.format != 'PNG':
                    raise ValueError('Expected PNG: ' + eid)
                dimensions = list(picture.size)
                picture.verify()
            rows.append((image, {
                'eventId': eid, 'file': eid + '.png', 'sha256': digest,
                'dimensions': dimensions, 'source': meta['source'],
                'existingArtworkSha256': existing, 'replacementReviewRequired': bool(existing),
                'prompt': meta['prompt'], 'visualReview': meta.get('visualReview') or meta.get('visual_qa'),
                'limitations': meta.get('limitations'),
                'checkpoint': str(batch.relative_to(CHECKPOINTS)),
                'status': 'CANDIDATE_REVIEW_REQUIRED', 'approval': 'NONE',
            }))
    if not args.write:
        print('PASS dry run:', len(rows), 'candidate stills. No files written.')
        return
    temporary = output.with_name(output.name + '.partial')
    temporary.mkdir(parents=True, exist_ok=False)
    try:
        for image, row in rows:
            shutil.copyfile(image, temporary / row['file'])
        (temporary / 'manifest.json').write_text(json.dumps({
            'scope': 'Private candidates only. No source, rights or founder approval.',
            'records': [row for _, row in rows],
        }, indent=2, ensure_ascii=False) + '\n')
        temporary.rename(output)
    except BaseException:
        shutil.rmtree(temporary)
        raise
    print('Packaged', len(rows), 'held candidates at', output)

if __name__ == '__main__':
    main()
