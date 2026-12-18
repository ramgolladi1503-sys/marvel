"""Import explicitly reviewed candidates as held artwork. Never approve a shot."""
import argparse
import fcntl
import tempfile
import hashlib
import json
import re
import shutil
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'docs/preproduction/cinematic-art'
POLICY = ROOT / 'cinematic/source_audit_policy.json'
AUDITS = ROOT / 'docs/preproduction/cinematic-qa'
CANDIDATES = ROOT / 'docs/preproduction/held-candidates'
CHECKPOINTS = ROOT.parent / 'checkpoints'

def read(path):
    return json.loads(path.read_text())

def encode(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + '\n').encode()

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def atomic_write(path, data):
    name = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            name = stream.name
            stream.write(data)
            stream.flush()
            import os
            os.fsync(stream.fileno())
        Path(name).replace(path)
        name = None
    finally:
        if name is not None:
            Path(name).unlink(missing_ok=True)

def exclusive_write(path, data):
    stream = path.open('xb')
    try:
        with stream:
            stream.write(data)
            stream.flush()
    except BaseException:
        path.unlink(missing_ok=True)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package', type=Path, required=True)
    parser.add_argument('--review', type=Path, required=True)
    parser.add_argument('--batch-id', required=True)
    parser.add_argument('--allow-alternatives', action='store_true')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    lock_dir = ROOT / '.cache'
    lock_dir.mkdir(exist_ok=True)
    with (lock_dir / 'review-import.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError('Another review import is active') from None
        run(args)

def run(args):
    if not re.fullmatch(r'[A-Za-z0-9_-]+', args.batch_id):
        raise ValueError('Invalid batch ID')
    package, review = args.package.resolve(), args.review.resolve()
    if not package.is_relative_to(CANDIDATES) or not (review.is_relative_to(CHECKPOINTS) or review.is_relative_to(CANDIDATES)):
        raise ValueError('Package and independent review must be local')
    source = read(ROOT / 'data/R15_scene_contracts.json')
    index = read(ROOT / 'docs/preproduction/CINEMATIC_INDEX.json')['events']
    blocked = read(ROOT / 'cinematic/blocked-scenes.json')
    art_policy = read(ROOT / 'cinematic/art_policy.json')
    package_bytes = (package / 'manifest.json').read_bytes()
    review_bytes = review.read_bytes()
    candidates = {}
    for row in json.loads(package_bytes)['records']:
        eid = row['eventId']
        if eid in candidates:
            raise ValueError('Duplicate package ID: ' + eid)
        candidates[eid] = row
    records = json.loads(review_bytes)['records']
    selected, seen = [], set()
    for finding in records:
        eid = finding['eventId']
        if (not re.fullmatch(r'[A-Za-z0-9_.-]+', eid) or eid in seen or eid not in candidates
                or eid not in source or eid in blocked):
            raise ValueError('Invalid review ID: ' + eid)
        seen.add(eid)
        row = candidates[eid]
        source_policy = source[eid]['source'].get('visible_set_policy', '')
        if source_policy.strip().lower().startswith('neutral production slate only'):
            raise ValueError('R15 restricts this event to a neutral production slate: ' + eid)
        if finding['sha256'] != row['sha256']:
            raise ValueError('Review hash mismatch: ' + eid)
        if finding['decision'] == 'EXCLUDE':
            continue
        if (finding['decision'] != 'ELIGIBLE_HOLD' or finding['flagReview'] != 'PASS'
                or not finding.get('inspection', '').strip()):
            raise ValueError('Explicit visual review required: ' + eid)
        image = (package / row['file']).resolve()
        if (not image.is_relative_to(package) or row['file'] != eid + '.png'
                or sha(image) != row['sha256'] or row['sha256'] in art_policy['blockedSha256']
                or row['source'] != source[eid]['source']
                or row['status'] != 'CANDIDATE_REVIEW_REQUIRED' or row['approval'] != 'NONE'):
            raise ValueError('Candidate evidence mismatch: ' + eid)
        existing = [art['sha256'] for art in index[eid]['art']]
        if row['sha256'] in existing or existing != row['existingArtworkSha256']:
            raise ValueError('Artwork inventory changed: ' + eid)
        if existing and not args.allow_alternatives:
            raise ValueError('Alternative requires explicit option: ' + eid)
        with Image.open(image) as picture:
            if picture.format != 'PNG' or list(picture.size) != row['dimensions']:
                raise ValueError('Invalid image: ' + eid)
            picture.verify()
        selected.append((eid, row, finding, image))
    if seen != set(candidates):
        raise ValueError('Review must account for every candidate')
    if not selected:
        raise ValueError('No eligible candidates')
    directory = ART / ('reviewed-' + args.batch_id) / 'diorama'
    audit = AUDITS / ('held-candidate-audit-' + args.batch_id + '.json')
    if directory.parent.exists() or audit.exists():
        raise ValueError('Batch destination already exists')
    provenance, findings = [], []
    for eid, row, finding, image in selected:
        filename = eid + '-' + row['sha256'][:10] + '.png'
        relative = str((directory / filename).relative_to(ROOT))
        if relative in art_policy['blockedPaths']:
            raise ValueError('Blocked destination: ' + eid)
        src = source[eid]['source']
        provenance.append({
            'eventId': eid, 'file': filename, 'sha256': row['sha256'],
            'prompt': row['prompt'], 'sourcePage': src['source_page'],
            'sourceDetail': src['source_detail'],
            'sourceNote': 'R15 source beat: ' + src['source_detail'] + '. Interpretive study.',
            'status': 'SOURCE_FIDELITY_REVIEW_REQUIRED', 'flagReview': 'PASS',
            'inspection': finding['inspection'], 'origin': 'local candidate, origin as supplied',
            'approval': 'NONE',
        })
        findings.append({'eventId': eid, 'sha256': row['sha256'], 'image': relative,
                         'disposition': 'HOLD_SOURCE_FIDELITY_REVIEW',
                         'inspection': finding['inspection'], 'approval': 'NONE'})
    original_policy = POLICY.read_bytes()
    policy = json.loads(original_policy)
    policy['holdAudits'].append({'file': str(audit.relative_to(ROOT)), 'field': 'disposition',
                                 'value': 'HOLD_SOURCE_FIDELITY_REVIEW'})
    if not args.write:
        print('PASS dry run:', len(selected), 'held candidates. No files written.')
        return
    review_copy = AUDITS / 'visual-reviews' / (args.batch_id + '.json')
    if review_copy.exists():
        raise ValueError('Review snapshot already exists')
    written_policy = encode(policy)
    owned = []
    directory.mkdir(parents=True, exist_ok=False)
    try:
        for (_, _, _, image), entry in zip(selected, provenance):
            shutil.copyfile(image, directory / entry['file'])
            if sha(directory / entry['file']) != entry['sha256']:
                raise ValueError('Copy mismatch')
        atomic_write(directory / 'provenance.json', encode(provenance))
        review_copy.parent.mkdir(parents=True, exist_ok=True)
        exclusive_write(review_copy, review_bytes); owned.append(review_copy)
        exclusive_write(audit, encode({'scope': 'Supplied visual review. Source fidelity and rights remain on hold.',
                                    'packageManifest': str((package / 'manifest.json').relative_to(ROOT)),
                                    'packageManifestSha256': hashlib.sha256(package_bytes).hexdigest(),
                                    'reviewSha256': hashlib.sha256(review_bytes).hexdigest(), 'reviewFile': str(review_copy.relative_to(ROOT)), 'records': findings,
                                    'reviewRecords': records, 'approval': 'NONE'})); owned.append(audit)
        if POLICY.read_bytes() != original_policy:
            raise ValueError('Policy changed during import')
        atomic_write(POLICY, written_policy)
    except BaseException:
        shutil.rmtree(directory.parent, ignore_errors=True)
        for path in owned:
            path.unlink(missing_ok=True)
        if POLICY.read_bytes() == written_policy:
            atomic_write(POLICY, original_policy)
        raise
    print('Imported', len(selected), 'held candidates. Rebuild indexes and validate before review.')

if __name__ == '__main__':
    main()
