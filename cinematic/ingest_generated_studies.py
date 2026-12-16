"""Import explicitly reviewed private stills. Never approve source fidelity."""
import argparse
import json
from pathlib import Path
import re
import shutil
from PIL import Image
from art_metadata_cache import ArtMetadataCache

ROOT = Path(__file__).resolve().parents[1]
INTAKE = ROOT / 'cinematic/generated_study_intake.json'
DEST = ROOT / 'docs/preproduction/cinematic-art/generated-20261215/diorama'
cache = ArtMetadataCache()


def sha(path):
    return cache.digest(path)


def read(path):
    return json.loads(path.read_text())


def run(stage=None, write=False):
    rows = read(INTAKE)['studies']
    contracts = read(ROOT / 'data/R15_scene_contracts.json')
    policy = read(ROOT / 'cinematic/art_policy.json')
    blocked = read(ROOT / 'cinematic/blocked-scenes.json')
    index = read(ROOT / 'docs/preproduction/CINEMATIC_INDEX.json')['events']
    manifest = []
    seen = set()
    for row in rows:
        eid, digest = row['eventId'], row['sha256']
        if (not re.fullmatch(r'[A-Za-z0-9_.-]+', eid) or eid in seen or eid not in contracts
                or eid in blocked or row.get('flagReview') != 'PASS'
                or not row.get('inspection') or digest in policy['blockedSha256']):
            raise ValueError('Ineligible intake: ' + eid)
        seen.add(eid)
        target = DEST / (eid + '.png')
        relative = str(target.relative_to(ROOT))
        if relative in policy['blockedPaths']:
            raise ValueError('Blocked path: ' + eid)
        replaces = row.get('replacesSha256')
        if replaces and not any(a['sha256'] == replaces for a in index[eid]['art']):
            raise ValueError('Prior source image missing: ' + eid)
        source = contracts[eid]['source']
        metadata = None
        if write:
            if stage is None:
                raise ValueError('--stage is required for writing')
            folder = (stage / eid).resolve()
            if not folder.is_relative_to(stage.resolve()):
                raise ValueError('Unsafe stage path')
            meta_path = (folder / row['metadata']).resolve()
            if not meta_path.is_relative_to(folder):
                raise ValueError('Unsafe metadata path')
            metadata = read(meta_path)
            name = metadata.get('file') or metadata.get('image')
            if not name:
                images = [p for p in folder.glob('*.png') if not p.name.startswith('._')]
                if len(images) != 1:
                    raise ValueError('Ambiguous staged image: ' + eid)
                name = images[0].name
            original = (folder / name).resolve()
            if (not original.is_relative_to(folder) or metadata.get('eventId') != eid
                    or metadata.get('sha256') != digest):
                raise ValueError('Staged image mismatch: ' + eid)
            with Image.open(original) as image:
                if image.format != 'PNG':
                    raise ValueError('Expected PNG: ' + eid)
            actual_digest, _ = cache.image(original)
            if actual_digest != digest:
                raise ValueError('Staged image mismatch: ' + eid)
            if target.exists() and sha(target) != digest:
                raise ValueError('Refusing to replace existing image: ' + eid)
        else:
            if not target.is_file() or sha(target) != digest:
                raise ValueError('Imported image mismatch: ' + eid)
        manifest.append({'eventId': eid, 'file': target.name, 'sha256': digest,
                         'prompt': row['prompt'], 'sourcePage': source['source_page'],
                         'sourceDetail': source['source_detail'],
                         'sourceNote': 'R15 source beat: ' + source['source_detail'] + '. Staging interpretive.',
                         'status': 'SOURCE_FIDELITY_REVIEW_REQUIRED', 'flagReview': 'PASS',
                         'inspection': row['inspection'], 'origin': 'built-in image_gen',
                         'revisionPrompt': row.get('revisionPrompt'), 'replacesSha256': replaces, 'approval': 'NONE'})
    if write:
        DEST.mkdir(parents=True, exist_ok=True)
        for row, entry in zip(rows, manifest):
            folder = (stage / row['eventId']).resolve()
            meta = read(folder / row['metadata'])
            name = meta.get('file') or meta.get('image') or next(p for p in folder.glob('*.png') if not p.name.startswith('._')).name
            target = DEST / entry['file']
            if not target.exists():
                shutil.copyfile(folder / name, target)
        (DEST / 'provenance.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n')
    else:
        actual = read(DEST / 'provenance.json')
        if actual != manifest:
            raise ValueError('Provenance differs from reviewed intake')
    cache.save()
    print(('Imported' if write else 'Verified'), len(manifest), 'held private studies')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    run(args.stage, args.write)
