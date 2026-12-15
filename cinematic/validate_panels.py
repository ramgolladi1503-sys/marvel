"""Verify all proposed frame files, source seals and storyboard links."""
from pathlib import Path
import hashlib
import json
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/preproduction'
read = lambda p: json.loads(p.read_text())
def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

manifest = read(OUT / 'cinematic-panels/manifest.json')
index = read(OUT / 'CINEMATIC_INDEX.json')
board = read(OUT / 'CINEMATIC_STORYBOARD.json')
seals = read(ROOT / 'cinematic/reviewed-art.json')
policy = read(ROOT / 'cinematic/art_policy.json')
assert set(manifest['events']) == set(index['events'])
panels = {p['id']: p for path in board['paths'] for p in path['panels']}
assert len(panels) == 6417
count = 0
for eid, row in manifest['events'].items():
    if 'frames' not in row:
        continue
    source = (ROOT / row['source']).resolve()
    assert source.is_relative_to(ROOT) and row['source'] not in policy['blockedPaths']
    assert row['sourceSha256'] not in policy['blockedSha256']
    assert digest(source) == row['sourceSha256'] == seals[row['source']]
    assert [f['phase'] for f in row['frames']] == ['establish','approach','hold']
    assert len({tuple(f['crop']) for f in row['frames']}) == 3
    for n, frame in enumerate(row['frames'], 1):
        path = (ROOT / frame['file']).resolve()
        assert path.is_relative_to(OUT / 'cinematic-panels')
        assert digest(path) == frame['sha256']
        with Image.open(path) as image:
            assert image.size == (manifest['config']['width'], manifest['config']['height'])
            image.load()
        assert panels[f'{eid}/{n}']['renderedPanel'] == frame
        count += 1
result = {'status':'PASS', 'scope':'2D crop integrity and linkage only',
          'frames':count, 'eventsWithFrames':count // 3, 'panelSlots':len(panels),
          'independentShotsApproved':0}
(OUT / 'cinematic-qa/panel-integrity.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result))
