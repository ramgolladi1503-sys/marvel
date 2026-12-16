"""Build private alternate screen boards using explicitly held visual studies."""
import argparse
import hashlib
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'docs/preproduction'
# These are interpretive examples for the screen's function, never approved art.
SELECTION = {
    '15': ['w39.1-1'], '16': ['w39.1-4'], '17': ['w42.4-s1'],
    '19': ['w39.1-4'], '21': ['w44.3-s1'], '24': ['w42.4-s1'],
    '28': ['w1-2'], '29': ['w1-11'], '33': ['w39.1-1', 'w39.1-4'],
    '34': ['w39.1-4'],
}
STYLE = """<style id="private-study-style">
.private-study{margin:0;min-width:0;background:#050811;border:1px solid #586174;
  border-radius:8px;overflow:hidden}
.private-study img{display:block;width:100%;height:clamp(150px,29vh,320px);object-fit:contain}
.private-study figcaption{padding:7px 10px;color:#e6bd75;font:11px/1.4 system-ui,sans-serif;
  letter-spacing:.04em}
.private-studies{display:grid;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));gap:8px;
  margin:0 0 12px;min-width:0}
.private-study-label{color:#e6bd75!important}
.private-study [hidden]{display:none}
.private-study-stage .fv-unavailable,.private-study-stage .fv-artnote{display:none}
.private-study img{transform-origin:center}
@media(max-width:700px){.private-study img{height:clamp(125px,24vh,210px)}
.private-studies{gap:5px}.private-study figcaption{font-size:9px}}
</style>"""


def read(path):
    return json.loads(path.read_text())


class ImageSources(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sources = []

    def handle_starttag(self, tag, attrs):
        if tag == 'img':
            self.sources.append(dict(attrs).get('src'))


def build():
    index = read(BASE / 'CINEMATIC_INDEX.json')
    policy = read(ROOT / 'cinematic/art_policy.json')
    spots = {r['eventId']: r for r in read(BASE / 'cinematic-qa/visual-spot-review.json')['rows']}
    contracts = read(BASE / 'SCREEN_CONTRACTS.json')
    art_map = {r['file']: r for r in read(BASE / 'CINEMATIC_ART_MAP.json')['images']}
    verified = {}
    result, manifest = {}, []
    for screen in contracts:
        sid = screen['id']
        chosen = []
        for eid in SELECTION.get(sid, []):
            candidates = index['events'][eid]['art']
            spot = spots.get(eid)
            if spot and spot['assessment'] == 'PROMISING':
                matches = [a for a in candidates if a['image'] == spot['image'] and a['sha256'] == spot['sha256']]
            elif len(candidates) == 1:
                matches = candidates
            else:
                raise ValueError('No unambiguous reviewed study: ' + eid)
            if len(matches) != 1:
                raise ValueError('Study does not match index: ' + eid)
            name, sha = matches[0]['image'], matches[0]['sha256']
            path = (ROOT / name).resolve()
            if (not path.is_relative_to(ROOT)
                    or name in policy['blockedPaths'] or sha in policy['blockedSha256']
                    or not any(a['image'] == name and a['sha256'] == sha and a['flagReview'] == 'PASS'
                               for a in candidates)
                    or hashlib.sha256(path.read_bytes()).hexdigest() != sha):
                raise ValueError('Ineligible study: ' + eid)
            chosen.append({'eventId': eid, 'image': name, 'sha256': sha})
        board = (BASE / 'screens' / sid / 'index.html').read_text()
        if chosen:
            figures = '<div class="private-studies">' + ''.join(
                '<figure class="private-study"><img src="../../../../' + html.escape(r['image'], quote=True)
                + '" alt="Held interpretive study ' + html.escape(r['eventId'], quote=True)
                + '"><figcaption>HOLD · ' + html.escape(r['eventId']) + ' · source review</figcaption></figure>'
                for r in chosen) + '</div>'
            if '<div class="fv-stage">' in board:
                board = board.replace('<div class="fv-stage">', '<div class="fv-stage private-study-stage">' + figures, 1)
            elif '<figure class="lv-study">' in board:
                board, count = re.subn(r'<figure class="lv-study">.*?</figure>', figures, board, count=1, flags=re.S)
                if count != 1:
                    raise ValueError('Missing study slot: ' + sid)
            elif '<aside class="controlpanel lv-panel"' in board:
                board = re.sub(r'(<aside class="controlpanel lv-panel"[^>]*>)',
                               lambda match: match.group(1) + figures, board, count=1)
            else:
                raise ValueError('Missing screen study stage: ' + sid)
        if '</head>' in board:
            board = board.replace('</head>', STYLE + '</head>', 1)
        else:
            board = board.replace('<body>', STYLE + '<body>', 1)
        if sid == '24':
            board = board.replace('</body>', '''<style>
            @media(max-width:700px){
              .lv-last18 .controlpanel.lv-panel{max-height:60%;scrollbar-width:thin}
            }
            </style></body>''', 1)
            board = board.replace('aria-label="Artifact history"', 'aria-label="Artifact history" tabindex="0"')
            board = board.replace('Artifact study unavailable', 'Artifact study · held')
            board = board.replace('No verified artifact image selected', 'Coin identity requires source review')
        if sid == '16':
            board = board.replace('</body>', """<script>
            (() => {
              const timeline = document.querySelector('#fv-timeline');
              const image = document.querySelector('.private-study img');
              if (!timeline || !image || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
              const update = () => image.style.transform = 'scale(' + (0.96 + Number(timeline.value) * .0004) + ')';
              timeline.addEventListener('input', update);
              document.querySelector('#fv-play').addEventListener('click', () => {
                const timer = setInterval(() => {
                  update();
                  if (+timeline.value >= 100 || !document.querySelector('#fv-play').disabled) clearInterval(timer);
                }, 100);
              });
              document.querySelector('#fv-pause').addEventListener('click', update);
              update();
            })();
            </script></body>""", 1)
        board = board.replace('PRIVATE DESIGN BOARD', 'PRIVATE HELD STUDY BOARD')
        # Include original world illustrations as well as event studies in the
        # manifest. A world illustration has no event association.
        images = ImageSources()
        images.feed(board)
        displayed = []
        for src in images.sources:
            if not src:
                raise ValueError('Missing image source: ' + sid)
            path = (BASE / 'screens' / sid / src).resolve()
            if not path.is_relative_to(ROOT):
                raise ValueError('Image outside project: ' + sid)
            name = path.relative_to(ROOT).as_posix()
            row = art_map.get(name)
            if not row or name in policy['blockedPaths'] or row['sha256'] in policy['blockedSha256']:
                raise ValueError('Unmapped or blocked image: ' + name)
            if row['status'] != 'INDEXED' and row.get('eventId') not in {r['eventId'] for r in chosen}:
                raise ValueError('Unselected held image: ' + name)
            if name not in verified:
                verified[name] = hashlib.sha256(path.read_bytes()).hexdigest()
            if verified[name] != row['sha256']:
                raise ValueError('Image hash mismatch: ' + name)
            if not any(r['image'] == name for r in displayed):
                displayed.append({'image': name, 'sha256': row['sha256'], 'eventId': row.get('eventId'),
                                  'world': row.get('world'), 'status': row['status']})
        result[sid] = board
        manifest.append({'screen': sid, 'studies': chosen, 'displayedArt': displayed, 'status': 'PRIVATE_REVIEW_ONLY',
                         'edges': [{'id': e['edge_id'], 'target': e['target']} for e in screen['edge_work_orders']]})
    return result, {'version': 1, 'mode': 'PRIVATE_SCREEN_STUDIES', 'screens': manifest}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    boards, manifest = build()
    output = {BASE / 'screens' / sid / 'study.html': content for sid, content in boards.items()}
    output[BASE / 'SCREEN_STUDIES.json'] = json.dumps(manifest, indent=2) + '\n'
    for path, content in output.items():
        if args.check:
            if not path.exists() or path.read_text() != content:
                parser.exit(1, 'Stale screen study: ' + str(path) + '\n')
        else:
            path.write_text(content)
    print(f"PASS: {len(boards)} private screen studies")


if __name__ == '__main__':
    main()
