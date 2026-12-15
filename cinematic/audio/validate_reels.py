"""Check the encoded score reels against the proposed recap timing."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import shutil
import subprocess

root = Path(__file__).resolve().parents[2]
out = root / 'docs/preproduction'
plan = json.loads((out / 'CINEMATIC_DIRECTOR.json').read_text())
manifest = json.loads((out / 'cinematic-reels/manifest.json').read_text())
probe = shutil.which('ffprobe')
if not probe:
    raise RuntimeError('ffprobe is required')
paths = {p['id']:p for p in plan['paths']}
pilot = json.loads((root / 'cinematic/pilot_direction.json').read_text())
westview = json.loads((root / 'cinematic/westview_direction.json').read_text())['scenes']
for path in paths.values():
    for scene in path['recap'] + path['observations']:
        if scene['id'] not in pilot and scene['id'] not in westview and 'soundProposal' in scene:
            assert scene['sound']['track'] == scene['soundProposal']['track'], scene['id']
assert len(manifest['paths']) == len(paths) == 205

def check(row):
    path = paths[row['pathId']]
    assert row['cues'] == path['soundArc']
    file = out / 'cinematic-reels' / row['file']
    data = json.loads(subprocess.check_output([probe,'-v','error','-show_streams',
                                               '-show_format','-of','json',str(file)]))
    stream = data['streams'][0]
    duration = float(data['format']['duration'])
    assert stream['codec_name'] == 'aac' and stream['channels'] == 2
    assert abs(duration - path['durationSeconds']) < .12, (row['pathId'],duration,path['durationSeconds'])
    return {'pathId':row['pathId'], 'durationSeconds':duration,
            'differenceSeconds':round(duration-path['durationSeconds'],4)}

with ThreadPoolExecutor(max_workers=4) as pool:
    results = list(pool.map(check,manifest['paths']))
report = {'status':'PASS','scope':'AAC stereo format, recap duration and authored cue alignment',
          'reels':len(results),'listeningReview':'PENDING','paths':results}
(out / 'cinematic-qa/reel-audit.json').write_text(json.dumps(report,indent=2)+'\n')
print('Validated',len(results),'timed score reels')
