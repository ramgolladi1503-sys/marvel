"""Read-only validation of held private 2D motion studies."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BASE = Path('docs/preproduction')
MODE = 'PRIVATE_2D_MOTION_STUDY'
STATUS = 'HOLD_SOURCE_FIDELITY_REVIEW'


def duration_matches(value):
    try:
        duration = float(value)
    except (ValueError, TypeError):
        return False
    return math.isfinite(duration) and abs(duration - 6) <= 0.30


def probe_file(path):
    result = subprocess.run(
        ['ffprobe', '-v', 'error', '-protocol_whitelist', 'file,crypto,data',
         '-show_streams', '-show_format', '-of', 'json', str(path)],
        capture_output=True, text=True, timeout=30, check=True)
    return json.loads(result.stdout)


def validate(root, manifest, index, director, policy, probe=probe_file):
    """Return errors without changing artifacts or promoting any study."""
    root = root.resolve()
    errors = []
    if not isinstance(manifest, dict) or manifest.get('version') != 1 or manifest.get('mode') != MODE:
        return ['Invalid manifest version or mode']
    rows = manifest.get('rows')
    if not isinstance(rows, list) or not rows:
        return ['Manifest must contain nonempty rows']
    events = index['events']
    scores = {}
    for path in director['paths']:
        for scene in path['recap'] + path['observations']:
            scores.setdefault(scene['id'], set()).add(scene['sound']['file'])
    blocked_paths = set(policy['blockedPaths'])
    blocked_hashes = set(policy['blockedSha256'])
    digests = {}
    seen_ids, seen_clips = set(), set()

    def checked_file(name, expected_hash, base):
        if not isinstance(name, str) or not name or Path(name).is_absolute():
            raise ValueError('Invalid relative path')
        path = (base / name).resolve()
        if not path.is_relative_to(base.resolve()) or not path.is_relative_to(root) or not path.is_file():
            raise ValueError('Missing file or path outside allowed root')
        if path not in digests:
            with path.open('rb') as stream:
                digests[path] = hashlib.file_digest(stream, 'sha256').hexdigest()
        if digests[path] != expected_hash:
            raise ValueError('File hash mismatch')
        return path

    for i, row in enumerate(rows):
        label = f'row {i}'
        try:
            if not isinstance(row, dict):
                raise ValueError('Invalid row')
            eid = row['eventId']
            if not isinstance(eid, str) or eid in seen_ids:
                raise ValueError('Duplicate or invalid event ID')
            label = eid
            seen_ids.add(eid)
            if row.get('status') != STATUS:
                raise ValueError('Study must remain held')
            if row.get('productionReleaseAuthorized') or row.get('approved'):
                raise ValueError('Study cannot authorize release')
            event = events.get(eid)
            if not event or event.get('id') != eid:
                raise ValueError('Unknown source event')
            name, sha = row['image'], row['sha256']
            if name in blocked_paths or sha in blocked_hashes:
                raise ValueError('Blocked artwork')
            matching = [a for a in event.get('art', []) if a.get('image') == name and a.get('sha256') == sha]
            if len(matching) != 1 or matching[0].get('flagReview') != 'PASS':
                raise ValueError('Image must match one flag-reviewed source asset')
            checked_file(name, sha, root)
            score = row['sourceScore']
            if score not in scores.get(eid, set()):
                raise ValueError('Score is not associated with this source event')
            checked_file(score, row['sourceScoreSha256'], root / BASE)
            clip = checked_file(row['clip'], row['clipSha256'], root / BASE)
            if not clip.is_relative_to((root / BASE / 'cinematic-motion').resolve()) or clip.suffix.lower() != '.mp4':
                raise ValueError('Clip must be an MP4 under cinematic-motion')
            if clip in seen_clips:
                raise ValueError('Duplicate clip')
            seen_clips.add(clip)
            if row['width'] != 1280 or row['height'] != 720 or not duration_matches(row['durationSeconds']) or abs(float(row['durationSeconds']) - 6) > 0.01:
                raise ValueError('Unexpected declared dimensions or duration')
            metadata = probe(clip)
            video = [s for s in metadata['streams'] if s.get('codec_type') == 'video']
            audio = [s for s in metadata['streams'] if s.get('codec_type') == 'audio']
            if len(video) != 1 or len(audio) != 1:
                raise ValueError('Expected one video and one audio stream')
            v, a = video[0], audio[0]
            if v.get('codec_name') != 'h264' or a.get('codec_name') != 'aac':
                raise ValueError('Expected H.264 video and AAC audio')
            if (v.get('width'), v.get('height')) != (1280, 720):
                raise ValueError('Video dimensions mismatch')
            for stream in (v, a, metadata['format']):
                if not duration_matches(stream['duration']):
                    raise ValueError('Media duration outside tolerance')
        except (KeyError, TypeError, ValueError, OSError, subprocess.SubprocessError) as exc:
            errors.append(f'{label}: {exc}')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    args = parser.parse_args()
    root = args.root.resolve()

    def load(path):
        return json.loads((root / path).read_text(encoding='utf-8'))

    try:
        manifest = load(BASE / 'cinematic-motion/manifest.json')
        errors = validate(root, manifest, load(BASE / 'CINEMATIC_INDEX.json'),
                          load(BASE / 'CINEMATIC_DIRECTOR.json'), load('cinematic/art_policy.json'))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f'Invalid input: {exc}\n')
    if errors:
        parser.exit(1, '\n'.join(errors) + '\n')
    print(f"PASS: {len(manifest['rows'])} held private motion studies. Production release remains unauthorized.")


if __name__ == '__main__':
    main()
