"""Standalone review-board compositions for screen states 01–18.

render(screen, base_html) accepts a SCREEN_CONTRACTS record. The returned HTML
retains the board's existing navigation script. Images are illustrative 2D
studies, and all edge actions remain proposals pending review.
"""
from html import escape
from pathlib import Path
from functools import lru_cache
import hashlib
import json
import re

LOCAL = 'docs/preproduction/cinematic-art/local/diorama/'
WORLD = 'docs/preproduction/cinematic-art/worlds/diorama/'
SERIES = 'docs/preproduction/cinematic-art/series/diorama/'
STARK = 'docs/preproduction/cinematic-art/stark/diorama/'
ASGARD = LOCAL + 'asgard.png'
WAKANDA = LOCAL + 'wakanda.png'
NY = LOCAL + 'manhattan-2012.png'
MALIBU = WORLD + 'malibu-personal-gift.png'
WESTVIEW = WORLD + 'westview-calendar.png'
JOTUNHEIM = WORLD + 'jotunheim-arrival.png'
SAKAAR = WORLD + 'sakaar-arrival-city.png'
ASGARD_INTERIOR = WORLD + 'asgard-jane-home.png'
BOUNDARY = SERIES + 'w39.6-3.png'
HOSPITAL = SERIES + 'w39.4-s1.png'
DOCUMENT = SERIES + 'w39.8-s1.png'
REALMS = [('Asgard', ASGARD), ('Wakanda', WAKANDA), ('Manhattan · 2012', NY)]


@lru_cache(maxsize=None)
def eligible(image):
    """Only show indexed studies whose reviewed and current hashes agree."""
    root = Path(__file__).resolve().parents[1]
    try:
        art = json.loads((root / 'docs/preproduction/CINEMATIC_ART_MAP.json').read_text())['images']
        reviewed = json.loads((root / 'cinematic/reviewed-art.json').read_text())
        policy = json.loads((root / 'cinematic/art_policy.json').read_text())
        row = next((r for r in art if r['file'] == image), None)
        if not row or row['status'] != 'INDEXED' or image in policy['blockedPaths']:
            return False
        digest = hashlib.sha256((root / image).read_bytes()).hexdigest()
        return digest == row['sha256'] == reviewed.get(image) and digest not in policy['blockedSha256']
    except (OSError, KeyError, ValueError):
        return False


def unavailable(label, note='Study held for review'):
    return (f'<div class="fv-unavailable"><span>{escape(note)}</span>'
            f'<strong>{escape(label)}</strong></div>')


def figure(label, image, extra=''):
    if not eligible(image):
        return unavailable(label)
    src = '../../../../' + image
    return (f'<figure class="fv-figure {extra}"><img src="{escape(src, quote=True)}" '
            f'alt="{escape(label, quote=True)} illustration"><figcaption>{escape(label)}</figcaption></figure>')


def art_panel(label, image, note=''):
    return (f'<div class="fv-art">{figure(label, image)}'
            f'<div class="fv-artnote">{escape(note)}</div></div>')


def panel(title, rows):
    return (f'<aside class="fv-panel"><div class="fv-small">{escape(title)}</div>'
            + ''.join(f'<div class="fv-row">{escape(row)}</div>' for row in rows) + '</aside>')


def stage(screen_id):
    if screen_id == '01':
        return '<div class="fv-horizon" aria-hidden="true"></div>'
    if screen_id == '06':
        return ('<div class="fv-world-grid">'
                + figure('Asgard', ASGARD) + figure('Earth · Manhattan', NY)
                + figure('Wakanda', WAKANDA) + unavailable('Titan', 'Study unavailable')
                + unavailable('TVA', 'Study unavailable')
                + '</div><div class="fv-artnote">Atlas studies · unavailable worlds remain held</div>')
    if screen_id == '02':
        return ('<div class="fv-nodes">' + ''.join(figure(n, f) for n, f in REALMS)
                + '</div><div class="fv-artnote">Illustrative realm studies</div>')
    if screen_id == '03':
        return panel('Choose a route', ['Start fresh', 'After Endgame', 'Select watched titles', 'Explore safely'])
    if screen_id == '04':
        return ('<fieldset class="fv-panel fv-permissions"><legend class="fv-small">Title permissions</legend>'
                '<label><input type="checkbox"> Iron Man</label>'
                '<label><input type="checkbox"> The Incredible Hulk</label>'
                '<label><input type="checkbox"> Iron Man 2</label>'
                '<p>Choose individual titles to allow.</p></fieldset>')
    if screen_id == '05':
        return panel('Saved journey', ['No saved location shown', 'Resume only when permitted', 'Clear progress requires confirmation'])
    if screen_id == '07':
        return ('<div class="fv-nodes fv-select">' + figure('Asgard · selected', ASGARD)
                + figure('Jotunheim · study', JOTUNHEIM) + figure('Sakaar · study', SAKAAR)
                + '</div><div class="fv-artnote">Illustrative nodes · choose a realm</div>')
    if screen_id == '08':
        return ('<div class="fv-nodes">' + figure('New York', NY) + figure('Malibu', MALIBU)
                + figure('Wakanda', WAKANDA) + '</div><div class="fv-artnote">Earth · region studies</div>')
    if screen_id == '09':
        return art_panel('Asgard · world study', ASGARD, 'History selection · visit when ready')
    if screen_id == '10':
        return ('<div class="fv-pair">' + figure('Approach · start', ASGARD)
                + figure('Destination · interior study', ASGARD_INTERIOR)
                + '</div><div class="fv-artnote">Two proposed frames · movement unverified</div>')
    if screen_id == '11':
        return ('<div class="fv-art">' + figure('Asgard · arrival study', ASGARD)
                + '<div class="fv-markers"><span>01 Landmark</span><span>02 Interior</span><span>03 Scene</span></div></div>')
    if screen_id == '12':
        return ('<div class="fv-panel fv-library"><div class="fv-small">Source library · sample</div>'
                '<label>Search titles <input id="fv-search" type="search" placeholder="Search titles"></label>'
                '<div class="fv-filters"><label>Format <select id="fv-format"><option>All</option>'
                '<option>Film</option><option>Episode</option></select></label>'
                '<label>Progress <select id="fv-progress"><option>All</option><option>Watched</option>'
                '<option>Unwatched</option></select></label></div>'
                '<div class="fv-result" data-format="Film" data-progress="Unwatched">Iron Man</div>'
                '<div class="fv-result" data-format="Film" data-progress="Watched">The Incredible Hulk</div>'
                '<div class="fv-result" data-format="Film" data-progress="Unwatched">Iron Man 2</div>'
                '<div class="fv-artnote" id="fv-count" aria-live="polite">3 sample results</div></div>')
    if screen_id == '13':
        return ('<div class="fv-panel"><div class="fv-small">Story route · Iron Man</div>'
                '<div class="fv-route"><span>01 · w1-1</span><span>02 · w1-2</span>'
                '<span>03 · w1-3</span></div><div class="fv-row">11 ordered recap stops</div>'
                '<div class="fv-row">Companion observations · separate rail</div>'
                '<div class="fv-artnote">Safe stop labels · example route</div></div>')
    if screen_id == '14':
        return panel('Title permission', ['Safe destination label', 'Continue · Cancel', 'No preview before permission'])
    if screen_id == '15':
        return art_panel('Scene setting · illustrative study', HOSPITAL, 'Place and date require source review')
    if screen_id == '16':
        return ('<div class="fv-pair">' + figure('01 · Establish', HOSPITAL)
                + figure('02 · Focus', HOSPITAL)
                + '</div><div class="fv-panel fv-transport"><label for="fv-timeline">Camera preview</label>'
                '<input id="fv-timeline" type="range" min="0" max="100" value="0">'
                '<div><button id="fv-play" type="button">Play preview</button> '
                '<button id="fv-pause" type="button" disabled>Pause</button> '
                '<output id="fv-time">0%</output></div></div>')
    if screen_id == '17':
        return ('<div class="fv-object">' + figure('Document · illustrative study', DOCUMENT)
                + '<div class="fv-locator">01 · Object locator pending</div></div>'
                + panel('Object details', ['Meaning · review required', 'Relationships · review required']))
    if screen_id == '18':
        return ('<div class="fv-pair">' + unavailable('Before', 'Same landmark study required')
                + unavailable('After', 'Same landmark study required')
                + '</div><div class="fv-panel fv-transport"><label for="fv-compare">Comparison</label>'
                '<input id="fv-compare" type="range" min="0" max="100" value="50" disabled>'
                '<div class="fv-artnote">Comparison held until both states are reviewed</div></div>')
    raise ValueError('Screen must be 01–18')


CSS = """
:root{color-scheme:dark;--bg:#050811;--gold:#e2b867;--cyan:#76e4ef;--muted:#b6c3ce}
*{box-sizing:border-box}html,body{margin:0;background:var(--bg);color:#f4f0e6;font-family:Arial,sans-serif}
body{min-height:100vh}.fv-board{position:relative;min-height:100vh;overflow:hidden;background:var(--bg);display:grid;grid-template-rows:70px 1fr 48px}
.fv-board header,.fv-board footer{display:flex;align-items:center;justify-content:space-between;padding:0 5%;border-bottom:1px solid #e2b86736;color:var(--gold);font-size:12px;letter-spacing:.17em;z-index:2}
.fv-brand{font:24px Georgia,serif;letter-spacing:.24em}.fv-board footer{border-top:1px solid #e2b86736;border-bottom:0;color:var(--muted);font-size:10px}
.fv-content{position:relative;display:grid;grid-template-columns:minmax(290px, .8fr) minmax(0,1.2fr);align-items:center;gap:3%;padding:3% 6% 5%;min-height:0}
.fv-copy{position:relative;z-index:1}.fv-small{color:var(--gold);font-size:12px;letter-spacing:.2em;text-transform:uppercase}
.fv-rule{width:48px;height:2px;background:var(--gold);margin:20px 0}.fv-copy h1{font:normal clamp(38px,5vw,78px)/1.05 Georgia,serif;letter-spacing:-.035em;margin:0 0 22px}
.fv-copy p{color:#dedbd3;font-size:clamp(16px,1.5vw,22px);line-height:1.5}.fv-actions{display:flex;flex-wrap:wrap;gap:9px;margin-top:24px}
.fv-actions button{border:1px solid #74879a;background:#142335;color:#f4f0e6;padding:12px 15px;border-radius:3px;cursor:pointer;font:inherit;font-size:14px}
.fv-actions button:first-child{background:var(--gold);border-color:var(--gold);color:#050811;font-weight:bold}
.fv-actions button:focus-visible{outline:2px solid var(--cyan);outline-offset:3px}
.fv-stage{position:relative;min-width:0}.fv-figure{margin:0;min-width:0;text-align:center}.fv-figure img{width:100%;height:auto;object-fit:contain;display:block}
.fv-figure figcaption{font:16px Georgia,serif;color:var(--gold);padding:8px 2px}.fv-artnote{text-align:center;color:var(--cyan);font-size:10px;letter-spacing:.12em;text-transform:uppercase;line-height:1.5;margin-top:14px}
.fv-nodes,.fv-pair{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;align-items:center}.fv-pair{grid-template-columns:repeat(2,minmax(0,1fr))}
.fv-select .fv-figure:first-child{border-bottom:2px solid var(--cyan)}.fv-panel{padding:22px;border:1px solid #e2b86755;background:linear-gradient(135deg,#192b40,#0b1728);box-shadow:0 15px 50px #0006}
.fv-permissions label{display:block;padding:10px 3px}.fv-permissions input{accent-color:var(--gold);margin-right:10px}.fv-permissions p{font-size:13px;color:var(--muted)}
.fv-row{padding:13px 4px;color:#e5e3da;border-bottom:1px solid #7890a438}.fv-row:last-child{border:0}.fv-panel .fv-small{margin-bottom:10px}
.fv-markers{display:flex;justify-content:center;gap:8px;flex-wrap:wrap;color:var(--cyan);font-size:12px}.fv-markers span{border:1px solid #76e4ef66;padding:6px}
.fv-world-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;align-items:center}
.fv-unavailable{min-height:95px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:8px;border:1px dashed #66849777;background:#0c1522;padding:12px;text-align:center}
.fv-unavailable span{font-size:10px;color:var(--muted);text-transform:uppercase;letter-spacing:.1em}.fv-unavailable strong{font:normal 18px Georgia,serif;color:var(--gold)}
.fv-library label,.fv-transport label{display:block;color:var(--muted);font-size:13px;margin:10px 0}
.fv-library input,.fv-library select{display:block;width:100%;background:#0b1728;color:#f4f0e6;border:1px solid #74879a;border-radius:3px;padding:9px;margin-top:5px;font:inherit}
.fv-filters,.fv-route{display:flex;gap:8px;flex-wrap:wrap}.fv-filters label{flex:1;min-width:90px}.fv-route{margin:18px 0;align-items:center}
.fv-route span{border:1px solid #76e4ef66;color:var(--cyan);padding:8px;font-size:13px}
.fv-result{border-bottom:1px solid #7890a438;padding:10px 0}.fv-result[hidden]{display:none}
.fv-transport{margin-top:12px}.fv-transport input{width:100%;accent-color:var(--cyan)}
.fv-transport button{background:#142335;color:#f4f0e6;border:1px solid #74879a;padding:8px 12px;border-radius:3px;cursor:pointer}
.fv-transport button:disabled{opacity:.55;cursor:default}.fv-transport output{color:var(--cyan);font-size:13px;margin-left:8px}
.fv-object{position:relative}.fv-locator{display:inline-block;margin:8px 0;padding:6px 10px;border:1px solid var(--cyan);color:var(--cyan);font-size:12px}
.fv-horizon{height:190px;position:relative;overflow:hidden;background-image:radial-gradient(1px 1px at 17% 21%,#d7e9ef 90%,transparent),radial-gradient(1px 1px at 53% 48%,#d7e9ef 90%,transparent),radial-gradient(1px 1px at 82% 12%,#d7e9ef 90%,transparent);background-size:93px 71px,139px 83px,117px 91px}
.fv-horizon:after{content:'';position:absolute;left:5%;right:5%;top:65%;height:1px;background:linear-gradient(90deg,transparent,var(--gold),transparent);box-shadow:0 0 18px var(--gold)}
@media(max-width:700px){.fv-board{grid-template-rows:56px 1fr 34px}.fv-board header,.fv-board footer{padding:0 18px;font-size:9px}.fv-brand{font-size:17px}.fv-board header span:last-child{display:none}
.fv-content{display:flex;flex-direction:column;justify-content:center;align-items:stretch;gap:22px;padding:20px 6% 26px}.fv-stage{order:0}.fv-copy{order:1}.fv-copy h1{font-size:38px;margin-bottom:12px}.fv-copy p{font-size:16px}.fv-rule{margin:10px 0}.fv-actions{margin-top:12px;gap:6px}.fv-actions button{font-size:13px;padding:10px 12px}
.fv-panel{padding:12px}.fv-permissions label{display:block;padding:10px 3px}.fv-permissions input{accent-color:var(--gold);margin-right:10px}.fv-permissions p{font-size:13px;color:var(--muted)}
.fv-row{padding:7px 3px;font-size:14px}.fv-figure figcaption{font-size:12px}.fv-artnote{font-size:8px;margin-top:6px}.fv-horizon{height:120px}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;animation:none!important;transition:none!important}}
"""

LOCAL_PREVIEW_SCRIPT = """
<script>
(() => {
  const search = document.querySelector('#fv-search');
  if (search) {
    const format = document.querySelector('#fv-format');
    const progress = document.querySelector('#fv-progress');
    const filter = () => {
      let count = 0;
      document.querySelectorAll('.fv-result').forEach(row => {
        const visible = row.textContent.toLowerCase().includes(search.value.trim().toLowerCase())
          && (format.value === 'All' || row.dataset.format === format.value)
          && (progress.value === 'All' || row.dataset.progress === progress.value);
        row.hidden = !visible;
        if (visible) count++;
      });
      document.querySelector('#fv-count').textContent = count + ' sample results';
    };
    search.addEventListener('input', filter);
    format.addEventListener('change', filter);
    progress.addEventListener('change', filter);
  }
  const timeline = document.querySelector('#fv-timeline');
  if (timeline) {
    const play = document.querySelector('#fv-play');
    const pause = document.querySelector('#fv-pause');
    let timer = null;
    const update = () => document.querySelector('#fv-time').textContent = timeline.value + '%';
    const stop = () => {
      if (timer !== null) clearInterval(timer);
      timer = null;
      play.disabled = false;
      pause.disabled = true;
    };
    timeline.addEventListener('input', update);
    play.addEventListener('click', () => {
      stop();
      if (+timeline.value >= 100) timeline.value = 0;
      play.disabled = true;
      pause.disabled = false;
      timer = setInterval(() => {
        timeline.value = Math.min(100, +timeline.value + 2);
        update();
        if (+timeline.value >= 100) stop();
      }, 100);
    });
    pause.addEventListener('click', stop);
  }
})();
</script>
"""


def render(screen, base_html):
    sid = str(screen['id']).zfill(2)
    if not 1 <= int(sid) <= 18:
        raise ValueError('Screen must be 01–18')
    edges = screen.get('edge_work_orders', screen.get('edges', []))
    buttons = ''.join(
        f'<button type="button" data-edge="{escape(str(e.get("edge_id", e.get("id", ""))), quote=True)}">'
        f'{escape(str(e["label"] if "label" in e else e.get("action", "")))}</button>'
        for e in edges
    )
    scripts = '\n'.join(re.findall(r'<script\b[^>]*>.*?</script>', base_html, re.I | re.S))
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{escape(screen["title"])}</title><style>{CSS}</style></head><body>'
            f'<main class="fv-board"><header><span class="fv-brand">LOREVERSE</span>'
            f'<span>THE VISITOR’S ODYSSEY</span></header><div class="fv-content">'
            f'<section class="fv-copy"><div class="fv-small">{escape(screen["act"])} · {sid}</div>'
            f'<div class="fv-rule"></div><h1>{escape(screen["title"])}</h1>'
            f'<p>{escape(screen["action"])}</p><div class="fv-actions">{buttons}</div></section>'
            f'<div class="fv-stage">{stage(sid)}</div></div><footer><span>PRIVATE DESIGN BOARD</span>'
            f'<span>STATE {sid} · REVIEW REQUIRED</span></footer></main>'
            f'{LOCAL_PREVIEW_SCRIPT if sid in ("12", "16") else ""}{scripts}</body></html>')


def validate(root):
    """Check contract coverage and the existence of referenced image studies."""
    import json
    root = Path(root)
    contracts = json.loads((root / 'docs/preproduction/SCREEN_CONTRACTS.json').read_text())
    for screen in contracts[:18]:
        html = render(screen, '')
        for src in re.findall(r'<img src="([^"]+)"', html):
            path = (root / 'docs/preproduction/screens' / screen['id'] / src).resolve()
            if not path.is_file():
                raise FileNotFoundError(path)
        for edge in screen['edge_work_orders']:
            if f'data-edge="{edge["edge_id"]}"' not in html:
                raise ValueError('Missing edge ' + edge['edge_id'])


if __name__ == '__main__':
    validate(Path(__file__).resolve().parents[1])
    print('Validated screen 01–18 artwork paths and navigation labels.')
