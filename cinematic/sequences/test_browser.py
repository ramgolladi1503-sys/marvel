"""Exercise the actual two-shot WebGL sequence with local Chrome."""
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json
import os

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
import argparse
parser = argparse.ArgumentParser()
parser.add_argument('sequence', choices=['w18-1', 'w6-8', 'w4-9'])
args = parser.parse_args()
HERE = Path(__file__).resolve().parent / args.sequence
OUT = ROOT / 'docs/preproduction/qa' / (args.sequence + '-sequence')
CHROME = os.environ.get('CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f'http://127.0.0.1:{server.server_port}/cinematic/sequences/{args.sequence}/'
    records = []
    labels = {'w18-1': ('valley', 'throne'), 'w6-8': ('city', 'portal'),
              'w4-9': ('intact', 'changed')}[args.sequence]
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=CHROME, headless=True,
                args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
            try:
                for name, viewport, motion in [
                    ('desktop', {'width': 1440, 'height': 900}, 'no-preference'),
                    ('mobile', {'width': 390, 'height': 844}, 'reduce')]:
                    page = browser.new_page(viewport=viewport, reduced_motion=motion)
                    page.add_init_script("""(() => {
                      const original=WebGL2RenderingContext.prototype.drawElements;
                      window.drawCount=0;
                      WebGL2RenderingContext.prototype.drawElements=function(...a) {
                        window.drawCount++;return original.apply(this,a);
                      };
                    })()""")
                    errors = []
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    page.goto(base, wait_until='domcontentloaded')
                    page.wait_for_function('window.sequenceReady', timeout=60000)
                    def capture(label, index):
                        result = page.evaluate("""() => {
                          window.drawCount=0;
                          const e=sequenceEvidence();return {...e,drawCalls:window.drawCount};
                        }""")
                        assert result['active'] == index and result['drawCalls'] > 0
                        assert result['visiblePixels'] > 100 and result['glError'] == 0
                        path = OUT / f'{name}-{label}.png'
                        page.screenshot(path=str(path))
                        result.update({'frame': str(path.relative_to(ROOT)),
                            'sha256': sha256(path.read_bytes()).hexdigest()})
                        return result
                    first = capture(labels[0], 0)
                    page.locator('#seek').fill('1')
                    page.wait_for_function('sequenceState().time === 1')
                    assert page.evaluate('sequenceState().eye') != first['eye']
                    if args.sequence == 'w4-9':
                        page.locator('#seek').fill('2.95')
                        page.wait_for_function('sequenceState().time === 2.95')
                        before_cut = page.evaluate('sequenceState().eye')
                    page.locator('#shot1').click()
                    page.wait_for_function('sequenceState().active === 1', timeout=60000)
                    second = capture(labels[1], 1)
                    if args.sequence == 'w4-9':
                        assert sum((a-b)**2 for a,b in zip(before_cut, second['eye'])) ** .5 < .1

                    has_sound = args.sequence == 'w18-1'
                    if has_sound:
                        page.locator('#sound').click()
                        page.wait_for_function('sequenceState().soundEnabled')
                        assert not page.evaluate('sequenceState().audioPlaying')
                    else:
                        assert not page.locator('#sound').is_visible()
                    page.locator('#reset').click()
                    page.wait_for_function('sequenceState().active === 0')
                    page.locator('#play').click()
                    if motion == 'reduce':
                        page.wait_for_function('sequenceState().active === 1', timeout=60000)
                    else:
                        try:
                            page.wait_for_function('sequenceState().time > 0', timeout=60000)
                        except Exception:
                            print('Playback diagnostic', name, page.evaluate('sequenceState()'),
                                  page.locator('#status').inner_text(), errors, flush=True)
                            raise
                        if has_sound:
                            page.wait_for_function('sequenceState().audioPlaying', timeout=10000)
                        page.locator('#play').click()
                    assert not errors, errors
                    records.append({'device': name, labels[0]: first, labels[1]: second,
                                    'reducedMotion': motion == 'reduce'})
                    page.close()
            finally:
                browser.close()
    finally:
        server.shutdown()
        thread.join()
    (OUT / 'manifest.json').write_text(json.dumps({
        'status': 'PASS', 'scope': 'Geometry, framebuffer, camera, cut and reduced motion',
        'sequenceManifestSha256': sha256((HERE / 'manifest.json').read_bytes()).hexdigest(),
        'records': records}, indent=2) + '\n')
    print('PASS', args.sequence, 'sequence on desktop and mobile')


if __name__ == '__main__':
    run()
