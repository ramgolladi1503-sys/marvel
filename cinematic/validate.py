"""Validate local source linkage and review seals. This cannot judge artwork."""
from pathlib import Path
import hashlib
import json
from html.parser import HTMLParser

root = Path(__file__).resolve().parents[1]
out = root / 'docs/preproduction'
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
index = read(out / 'CINEMATIC_INDEX.json')
board = read(out / 'CINEMATIC_STORYBOARD.json')
policy = read(root / 'cinematic/art_policy.json')
seals = read(root / 'cinematic/reviewed-art.json')
contracts = read(root / 'data/R15_scene_contracts.json')
edges = read(out / 'TRANSITIONS.json')
assert len(index['chapters']) == len(board['paths']) == 205
assert len(index['events']) == len(contracts) == 2139
assert set(index['events']) == set(contracts)
assert len(board['screens']) == 36 and len(board['transitions']) == len(edges) == 107
director = read(out / 'CINEMATIC_DIRECTOR.json')
scenes = {s['id']: s for path in director['paths'] for s in path['recap'] + path['observations']}
assert set(scenes) == set(contracts)
panels = [p for path in board['paths'] for p in path['panels']]
assert len(panels) == 6417 and len({p['id'] for p in panels}) == 6417
assert {p['eventId'] for p in panels} == set(contracts)
class EdgeControls(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
    def handle_starttag(self, tag, attrs):
        if tag == 'button':
            self.ids.extend(v for k, v in attrs if k == 'data-edge')

controls = []
for screen in board['screens']:
    parser = EdgeControls()
    parser.feed((out / screen['board']).read_text())
    controls.extend(parser.ids)
assert sorted(controls) == sorted(edge['id'] for edge in edges)
rows = [r for e in index['events'].values() for r in e['art']]
rows += [r for group in index['worlds'].values() for r in group]
for row in rows:
    path = (root / row['image']).resolve()
    assert path.is_relative_to(root) and path.is_file()
    assert row['image'] not in policy['blockedPaths']
    assert row['sha256'] not in policy['blockedSha256']
    assert row['flagReview'] == 'PASS' and row['style'] == 'CIRCULAR_DIORAMA'
    assert sha(path) == row['sha256'] == seals[row['image']]
for p in panels:
    assert all(p['sound'][k] == scenes[p['eventId']]['sound'][k]
               for k in ('track', 'file', 'default', 'fadeInSeconds', 'fadeOutSeconds'))
    assert (out / p['sound']['file']).is_file()
    if p['image']:
        assert seals[p['image']] == p['imageSha256']
    else:
        assert p['status'] == 'UNBUILT'
result = {'status': 'PASS', 'scope': 'Source linkage and local review seals only',
          'screens': 36, 'navigationChoices': 107, 'paths': 205, 'events': 2139,
          'panelSlots': 6417, 'renderedEdgeControls': len(controls), 'indexedArtRows': len(rows),
          'limitations': ['Visual quality and flag absence require human inspection.',
                          'Founder approval is pending.']}
(out / 'cinematic-qa/validation.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
