"""Capture local Chrome board evidence. Select screens for incremental updates."""
from pathlib import Path
import argparse
import hashlib
import json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/preproduction'
MANIFEST = OUT / 'qa/BOARD_CAPTURES.json'
parser = argparse.ArgumentParser()
parser.add_argument('--screen', action='append', default=[],
                    help='Two-digit screen ID. Repeat to recapture selected boards.')
args = parser.parse_args()
screens = json.loads((OUT / 'SCREEN_MANIFEST.json').read_text())
known = {s['id'] for s in screens}
if not set(args.screen) <= known:
    parser.error('Unknown screen ID')
if args.screen:
    previous = json.loads(MANIFEST.read_text())
    rows = [r for r in previous if r['screen'] not in args.screen]
else:
    rows = []
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
        headless=True)
    page = browser.new_page(device_scale_factor=1)
    for screen in screens:
        if args.screen and screen['id'] not in args.screen:
            continue
        board_hash = hashlib.sha256((OUT / screen['board']).read_bytes()).hexdigest()
        for device, width, height in [('desktop', 1440, 900), ('mobile', 390, 844)]:
            page.set_viewport_size({'width': width, 'height': height})
            page.goto(f"http://127.0.0.1:8767/docs/preproduction/{screen['board']}")
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert page.evaluate('Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)')
            edges = page.locator('[data-edge]').evaluate_all('(els)=>els.map(e=>e.dataset.edge)')
            assert set(edges) == {e['id'] for e in screen['edges']}
            path = OUT / screen[device]
            page.screenshot(path=str(path))
            rows.append({'screen': screen['id'], 'device': device, 'viewport': [width, height],
                         'browser': browser.version, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                         'boardSha256': board_hash, 'revision': 3 if args.screen else 2,
                         'status': 'BOARD_CAPTURED_REVIEW_REQUIRED'})
    browser.close()
rows.sort(key=lambda r: (r['screen'], r['device']))
assert {(r['screen'], r['device']) for r in rows} == {(s, d) for s in known for d in ('desktop', 'mobile')}
temp = MANIFEST.with_suffix('.partial.json')
temp.write_text(json.dumps(rows, indent=2) + '\n')
temp.replace(MANIFEST)
print('Captured', len(args.screen) if args.screen else len(screens), 'screens')
