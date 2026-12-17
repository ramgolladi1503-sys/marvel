"""Exercise the actual two-shot WebGL sequence with local Chrome."""
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json
import os

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = ROOT / 'docs/preproduction/qa/w18-1-sequence'
CHROME = os.environ.get('CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f'http://127.0.0.1:{server.server_port}/cinematic/sequences/w18-1/'
    records = []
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
                    valley = capture('valley', 0)
                    page.locator('#seek').fill('1')
                    page.wait_for_function('sequenceState().time === 1')
                    assert page.evaluate('sequenceState().eye') != valley['eye']
                    page.locator('#throne').click()
                    page.wait_for_function('sequenceState().active === 1', timeout=60000)
                    throne = capture('throne', 1)
                    page.locator('#sound').click()
                    page.wait_for_function('sequenceState().soundEnabled')
                    assert not page.evaluate('sequenceState().audioPlaying')
                    page.locator('#reset').click()
                    page.wait_for_function('sequenceState().active === 0')
                    page.locator('#play').click()
                    if motion == 'reduce':
                        page.wait_for_function('sequenceState().active === 1', timeout=60000)
                    else:
                        page.wait_for_function('sequenceState().time > 0 && sequenceState().audioPlaying', timeout=10000)
                        page.locator('#play').click()
                    assert not errors, errors
                    records.append({'device': name, 'valley': valley, 'throne': throne,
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
    print('PASS valley and throne sequence on desktop and mobile')


if __name__ == '__main__':
    run()
