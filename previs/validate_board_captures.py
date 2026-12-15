"""Validate captured screen boards, linked art and transition strip files."""
from html.parser import HTMLParser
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

class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sources = []
    def handle_starttag(self, tag, attrs):
        if tag == 'img':
            self.sources.extend(v for k, v in attrs if k == 'src')

screens = read(OUT / 'SCREEN_MANIFEST.json')
captures = read(OUT / 'qa/BOARD_CAPTURES.json')
edges = read(OUT / 'TRANSITIONS.json')
seals = read(ROOT / 'cinematic/reviewed-art.json')
policy = read(ROOT / 'cinematic/art_policy.json')
index = read(OUT / 'CINEMATIC_INDEX.json')
rows = [r for e in index['events'].values() for r in e['art']]
rows += [r for group in index['worlds'].values() for r in group]
eligible = {r['image'] for r in rows if r['status'] != 'HOLD_SOURCE_FIDELITY_REVIEW'}
assert len(screens) == 36 and len(edges) == 107
assert len(captures) == 72
assert {(c['screen'], c['device']) for c in captures} == {
    (s['id'], d) for s in screens for d in ('desktop', 'mobile')}
for capture in captures:
    assert capture['status'] == 'BOARD_CAPTURED_REVIEW_REQUIRED'
    expected = (1440, 900) if capture['device'] == 'desktop' else (390, 844)
    assert tuple(capture['viewport']) == expected
    path = OUT / 'screens' / capture['screen'] / (capture['device'] + '.png')
    assert digest(path) == capture['sha256']
    if capture.get('boardSha256'):
        assert digest(OUT / 'screens' / capture['screen'] / 'index.html') == capture['boardSha256']
    with Image.open(path) as image:
        assert image.size == expected
        image.load()
art_links = 0
for screen in screens:
    board = OUT / screen['board']
    parser = Images()
    parser.feed(board.read_text())
    for src in parser.sources:
        path = (board.parent / src).resolve()
        assert path.is_relative_to(ROOT)
        rel = str(path.relative_to(ROOT))
        assert rel in seals and rel in eligible and rel not in policy['blockedPaths']
        assert digest(path) == seals[rel] and seals[rel] not in policy['blockedSha256']
        art_links += 1
for edge in edges:
    for device in ('desktop', 'mobile'):
        path = OUT / edge['strips'][device]
        with Image.open(path) as image:
            image.load()
result = {'status':'PASS', 'scope':'capture integrity and links',
          'screens':len(screens), 'captures':len(captures),
          'transitionStrips':len(edges)*2, 'artLinks':art_links}
(OUT / 'cinematic-qa/board-integrity.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result))
