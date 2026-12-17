"""Verify authored 2D framing and accessible scene reveals in local Chrome."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    framing = json.loads((ROOT / 'cinematic/checkpoint_framing.json').read_text())
    results = []
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT))) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=os.environ.get(
                    'CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),
                    headless=True)
                try:
                    for width, height in [(1440, 900), (390, 844)]:
                        page = browser.new_page(viewport={'width': width, 'height': height})
                        try:
                            for eid, spec in framing.items():
                                page.goto(f'http://127.0.0.1:{server.server_port}/cinematic/checkpoint-review.html?scene={eid}')
                                page.wait_for_function("""id => document.querySelector('#status').textContent.startsWith(id + ' ·') &&
                                    document.querySelector('#still').naturalWidth > 0""", arg=eid)
                                hotspot = page.locator('#hotspot')
                                assert hotspot.is_visible()
                                pos = hotspot.evaluate("(el) => [parseFloat(el.style.left)/100, parseFloat(el.style.top)/100]")
                                assert all(abs(x-y) < .0001 for x,y in zip(pos, spec['focus']))
                                hotspot.click()
                                assert page.locator('#beat').is_visible()
                                page.locator('#play').click()
                                assert page.locator('#still').evaluate('(el) => el.getAnimations().length > 0')
                                assert not hotspot.is_visible()
                                page.locator('#stop').click()
                                assert hotspot.is_visible()
                                results.append({'eventId': eid, 'viewport': [width, height],
                                                'focus': pos, 'reveal': True, 'playback': True})
                        finally:
                            page.close()
                    version = browser.version
                finally:
                    browser.close()
        finally:
            server.shutdown()
    out = ROOT / 'docs/preproduction/qa/CHECKPOINT_FRAMING_TEST.json'
    out.write_text(json.dumps({'scope': 'Authored 2D crop proposals only', 'browser': version,
                               'productionApproval': False, 'results': results}, indent=2) + '\n')
    print('PASS', len(results), 'framing checks')


if __name__ == '__main__':
    main()
