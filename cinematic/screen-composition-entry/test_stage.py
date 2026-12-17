"""Check opening WebGL output, explicit transitions and opt-in controls."""
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json, os
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/preproduction/qa/OPENING_STAGE_TEST.json'


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    results = []
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(
                    executable_path=os.environ.get('CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),
                    headless=True, args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
                try:
                    base = f'http://127.0.0.1:{server.server_port}/cinematic/screen-composition-entry/'
                    for width, height in [(1440, 900), (390, 844)]:
                        page = browser.new_page(viewport={'width': width, 'height': height}, reduced_motion='reduce')
                        requests, errors, frames = [], [], []
                        page.on('request', lambda r: requests.append(r.url))
                        page.on('pageerror', lambda e: errors.append(str(e)))
                        page.goto(base + '?screen=01')
                        page.wait_for_function("document.querySelector('.opening-stage canvas')?.stageEvidence")
                        page.wait_for_timeout(150)
                        assert not any('ambience-open.wav' in r for r in requests)
                        for screen in ('01', '02'):
                            if screen == '02':
                                page.get_by_role('button', name='Enter', exact=True).click()
                                page.wait_for_function("document.querySelector('#kicker').textContent === 'SCREEN 02'")
                                page.wait_for_timeout(100)
                            evidence = page.evaluate("document.querySelector('.opening-stage canvas').stageEvidence()")
                            assert evidence['drawCalls'] >= 2 and evidence['litPixels'] > 20 and evidence['glError'] == 0
                            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                            frames.append({'screen': screen, 'evidence': evidence})
                        page.get_by_role('button', name='Enable sound').click()
                        page.wait_for_function("document.querySelector('#stage-sound').getAttribute('aria-pressed') === 'true'")
                        page.get_by_role('button', name='Mute sound').click()
                        page.get_by_role('button', name='Skip', exact=True).click()
                        page.wait_for_function("location.pathname.includes('screen-composition-routes') && location.search.includes('03')")
                        assert not errors, errors
                        results.append({'viewport': [width, height], 'frames': frames, 'reducedMotionRoute': 'PASS'})
                        page.close()
                    page = browser.new_page(reduced_motion='no-preference')
                    page.goto(base + '?screen=01')
                    page.get_by_role('button', name='Enter', exact=True).click()
                    page.wait_for_timeout(300)
                    assert page.locator('#kicker').inner_text() == 'SCREEN 01'
                    page.wait_for_function("document.querySelector('#kicker').textContent === 'SCREEN 02'", timeout=10000)
                    page.close()
                    version = browser.version
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join()
    files = ['cinematic/screen-composition-entry/' + f for f in ('stage.js', 'app.js', 'style.css')]
    OUT.write_text(json.dumps({'status': 'PASS', 'approval': 'NONE', 'browser': version,
                               'scope': 'Opening stage framebuffer and interaction only',
                               'animatedRoute': 'PASS', 'viewports': results,
                               'sources': {f: sha256((ROOT / f).read_bytes()).hexdigest() for f in files}},
                              indent=2) + '\n')
    print('PASS opening stage')


if __name__ == '__main__':
    main()
