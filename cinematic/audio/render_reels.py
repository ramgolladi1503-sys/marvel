"""Assemble timed original score studies for each proposed recap."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import subprocess
import wave
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/preproduction'
SCORES = OUT / 'cinematic-audio'
REELS = OUT / 'cinematic-reels'
REELS.mkdir(exist_ok=True)
plan = json.loads((OUT / 'CINEMATIC_DIRECTOR.json').read_text())
manifest = json.loads((SCORES / 'manifest.json').read_text())
ffmpeg = shutil.which('ffmpeg')
if not ffmpeg:
    raise RuntimeError('ffmpeg is required for local score encoding')
editorial_dir = OUT / 'cinematic-editorial-audio'
editorial = json.loads((editorial_dir / 'manifest.json').read_text())['scores']
def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()
rate = manifest['sampleRate']
tracks = {}
for track in manifest['tracks']:
    with wave.open(str(SCORES / track['mix'])) as f:
        assert f.getnchannels() == 2 and f.getsampwidth() == 2 and f.getframerate() == rate
        tracks[track['id']] = np.frombuffer(f.readframes(f.getnframes()), dtype='<i2').astype(np.float32).reshape(-1,2) / 32768

for eid, score in editorial.items():
    mix = score['files']['mix']
    path = editorial_dir / mix['file']
    if sha(path) != mix['sha256']:
        raise ValueError('Editorial mix hash mismatch: ' + eid)
    with wave.open(str(path)) as f:
        if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (2, 2, rate):
            raise ValueError('Editorial mix format mismatch: ' + eid)
        tracks['editorial-' + eid] = np.frombuffer(
            f.readframes(f.getnframes()), dtype='<i2').astype(np.float32).reshape(-1,2) / 32768

parser = argparse.ArgumentParser()
parser.add_argument('--path-id', action='append', default=[], help='Render only these path IDs')
parser.add_argument('--workers', type=int, default=1, choices=range(1, 5),
                    help='Concurrent local encoders, capped at four')
args = parser.parse_args()
known = {p['id'] for p in plan['paths']}
if not set(args.path_id) <= known:
    parser.error('Unknown path ID')
if args.path_id:
    manifest_path = REELS / 'manifest.json'
    existing = json.loads(manifest_path.read_text())['paths'] if manifest_path.exists() else []
    rows = [r for r in existing if r['pathId'] not in args.path_id]
    if {r['pathId'] for r in rows} != known - set(args.path_id):
        raise RuntimeError('Partial rendering requires a complete existing manifest')
else:
    rows = []
def render(path):
    scenes = path['recap']
    chunks, previous, cursor = [], None, 0
    names = [('editorial-' + s['id']) if s['id'] in editorial else s['sound']['track'] for s in scenes]
    for i, scene in enumerate(scenes):
        name = names[i]
        if scene['id'] in editorial and editorial[scene['id']]['sourceBeat'] != scene['sourceBeat']:
            raise ValueError('Editorial source mismatch: ' + scene['id'])
        track = tracks[name]
        n = round(scene['durationSeconds'] * rate)
        if name != previous:
            cursor = 0
        samples = track[(np.arange(n) + cursor) % len(track)].copy()
        cursor = (cursor + n) % len(track)
        if name != previous:
            fade = min(n, round(scene['sound']['fadeInSeconds'] * rate))
            samples[:fade] *= np.linspace(0,1,fade, dtype=np.float32)[:,None]
        following = names[i+1] if i+1 < len(scenes) else None
        if following != name:
            fade = min(n, round((1.6 if following is None else scene['sound']['fadeOutSeconds']) * rate))
            samples[-fade:] *= np.linspace(1,0,fade, dtype=np.float32)[:,None]
        chunks.append((samples * 32767).astype('<i2'))
        previous = name
    if not chunks:
        return None
    target = REELS / (path['id'] + '.m4a')
    temp = REELS / (path['id'] + '.partial.m4a')
    command = [ffmpeg, '-v','error','-y','-f','s16le','-ar',str(rate),'-ac','2',
               '-i','pipe:0','-c:a','aac','-b:a','160k','-movflags','+faststart',str(temp)]
    proc = subprocess.Popen(command, stdin=subprocess.PIPE)
    try:
        for chunk in chunks:
            proc.stdin.write(chunk.tobytes())
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError('Score encoding failed for '+path['id'])
        temp.replace(target)
    except BaseException:
        proc.kill()
        if temp.exists(): temp.unlink()
        raise
    return {'pathId':path['id'], 'file':target.name, 'durationSeconds':path['durationSeconds'],
            'cues':path['soundArc'], 'sha256':sha(target),
            'editorialEvents':[s['id'] for s in scenes if s['id'] in editorial]}

selected = [p for p in plan['paths'] if not args.path_id or p['id'] in args.path_id]
with ThreadPoolExecutor(max_workers=args.workers) as pool:
    futures = [pool.submit(render, path) for path in selected]
    for completed, future in enumerate(as_completed(futures), 1):
        row = future.result()
        if row:
            rows.append(row)
        if completed % 20 == 0:
            print('Encoded', completed, 'of', len(selected), flush=True)
rows.sort(key=lambda r: next(i for i,p in enumerate(plan['paths']) if p['id'] == r['pathId']))
manifest_temp = REELS / 'manifest.partial.json'
manifest_temp.write_text(json.dumps({
    'status':'ORIGINAL_PROPOSED_SCORE_ASSEMBLY', 'format':'AAC stereo M4A',
    'note':'Timed reuse of original score studies. Listening and creative approval remain pending.',
    'paths':rows},indent=2)+'\n')
manifest_temp.replace(REELS / 'manifest.json')
print('Rendered', len(selected), 'timed score reels')
