"""Stage reviewed 2D studies as held checkpoints. Dry run unless --write is set."""
import argparse
import json
import fcntl
from pathlib import Path
import re
import shutil
import tempfile

from PIL import Image
from import_reviewed_candidates import atomic_write, encode, sha

ROOT = Path(__file__).resolve().parents[1]


def prepare(root, recipe):
    contracts = json.loads((root / 'data/R15_scene_contracts.json').read_text())
    policy = json.loads((root / 'cinematic/art_policy.json').read_text())
    blocked = json.loads((root / 'cinematic/blocked-scenes.json').read_text())
    index = json.loads((root / 'docs/preproduction/CHECKPOINT_REVIEW_INDEX.json').read_text())
    seen = {r['id'] for r in index['records']}
    batch = recipe['batch']
    if not re.fullmatch(r'next-art-wave-[A-Za-z0-9-]+', batch):
        raise ValueError('Invalid batch name')
    dest = root / 'docs/preproduction/nonproduction-art-checkpoints' / batch
    if dest.exists():
        raise ValueError('Batch already exists')
    rows, notes, framing, images = [], {}, {}, []
    for item in recipe['records']:
        eid = item['id']
        if not re.fullmatch(r'[A-Za-z0-9_.-]+', eid) or eid in seen or eid in blocked or eid not in contracts:
            raise ValueError('Unknown, duplicate or blocked event: ' + eid)
        seen.add(eid)
        source = contracts[eid]['source']
        if not source.get('visible_set_policy', '').startswith('Provisional study'):
            raise ValueError('Source does not permit set study: ' + eid)
        image = Path(item['image']).resolve(strict=True)
        digest = sha(image)
        if digest != item['sha256'] or digest in policy['blockedSha256']:
            raise ValueError('Image hash mismatch or blocked: ' + eid)
        with Image.open(image) as im:
            if im.format != 'PNG':
                raise ValueError('PNG required: ' + eid)
            dimensions = list(im.size)
            im.verify()
        focus = item['focus']
        if len(focus) != 2 or not all(isinstance(x, (float, int)) and 0 <= x <= 1 for x in focus):
            raise ValueError('Invalid focus: ' + eid)
        if not item['observation'].strip() or not item['prompt'].strip():
            raise ValueError('Observation and prompt required: ' + eid)
        fields = ['id', 'unit', 'title', 'kind', 'order', 'observation_index',
                  'source_detail', 'source_cue', 'source_page', 'location']
        rows.append({'id': eid, 'filename': eid + '.png', 'sha256': digest,
                     'size_bytes': image.stat().st_size, 'dimensions_px': dimensions,
                     'prompt': item['prompt'], 'status': 'HOLD_SOURCE_FIDELITY_REVIEW',
                     'source_mapping': {'R15': {k: source.get(k) for k in fields}},
                     'review': {'flags': 'PENDING_FULL_RESOLUTION_REVIEW',
                                'location': 'INTERPRETIVE_UNVERIFIED', 'identity': 'UNVERIFIED',
                                'productionApproved': False}})
        notes[eid] = {'sha256': digest, 'status': 'PROVISIONAL_COMPOSITION_REVIEW',
                      'observation': item['observation'], 'productionApproved': False}
        framing[eid] = {'sha256': digest, 'focus': focus, 'scale': [1, 1.08, 1.08],
                        'timing': [0, .6, 1], 'status': 'EDITORIAL_2D_PROPOSAL'}
        images.append((image, eid + '.png', digest))
    if not rows:
        raise ValueError('Empty batch')
    return dest, rows, notes, framing, images


def stage(root, recipe, write=False):
    dest, rows, notes, framing, images = prepare(root, recipe)
    if not write:
        return len(rows)
    paths = [root / 'cinematic/visual_review_notes.json', root / 'cinematic/checkpoint_framing.json']
    original = [p.read_bytes() for p in paths]
    updates = []
    for raw, additions in zip(original, [notes, framing]):
        data = json.loads(raw)
        if set(data) & set(additions):
            raise ValueError('Review or framing already exists')
        data.update(additions)
        updates.append(encode(data))
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        temp = Path(tmp) / 'batch'
        temp.mkdir()
        for image, name, digest in images:
            shutil.copyfile(image, temp / name)
            if sha(temp / name) != digest:
                raise ValueError('Copy hash mismatch: ' + name)
        (temp / 'manifest.json').write_bytes(encode({'batch': dest.name, 'status': 'HOLD', 'records': rows}))
        if dest.exists() or any(p.read_bytes() != raw for p, raw in zip(paths, original)):
            raise ValueError('Checkpoint state changed')
        temp.rename(dest)
    try:
        for p, data in zip(paths, updates):
            atomic_write(p, data)
    except BaseException:
        for p, old, new in zip(paths, original, updates):
            if p.read_bytes() == new:
                atomic_write(p, old)
        shutil.rmtree(dest)
        raise
    return len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('recipe', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    lock_dir = ROOT / '.cache'
    lock_dir.mkdir(exist_ok=True)
    with (lock_dir / 'review-import.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError('Another review import is active') from None
        count = stage(ROOT, json.loads(args.recipe.read_text()), args.write)
    print('Staged' if args.write else 'Validated', count, 'held studies')
    if args.write:
        print('Rebuild the checkpoint review index and run browser QA.')


if __name__ == '__main__':
    main()
