"""Verify the two aligned street states in a real local WebGL browser."""
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json, os
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/preproduction/qa/street-state-comparison'


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(
                    executable_path=os.environ.get('CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),
                    headless=True, args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
                try:
                    page = browser.new_page(viewport={'width': 1440, 'height': 900}, reduced_motion='reduce')
                    requests, errors, frames = [], [], []
                    page.on('request', lambda r: requests.append(r.url))
                    page.on('pageerror', lambda e: errors.append(str(e)))
                    page.goto(f'http://127.0.0.1:{server.server_port}/studies/hongkong-w14-s7/view.html')
                    page.wait_for_function('window.studyReady === true')
                    assert not any('street-reassembling.glb' in r for r in requests)
                    for state in ('rebuilt', 'reassembling', 'rebuilt'):
                        if page.evaluate('studyState()') != state:
                            page.locator('#state').click()
                            page.wait_for_function('(s) => studyState() === s', arg=state)
                        evidence = page.evaluate('studyEvidence()')
                        assert evidence['glError'] == 0
                        assert min(evidence['drawCalls'], evidence['triangles'], evidence['visiblePixels']) > 0
                        if len(frames) < 2:
                            data = page.screenshot()
                            file = state + '.png'
                            (OUT / file).write_bytes(data)
                            frames.append({'state': state, 'file': file, 'sha256': sha256(data).hexdigest(),
                                           'evidence': evidence})
                    assert frames[0]['evidence']['triangles'] != frames[1]['evidence']['triangles']
                    assert not errors, errors
                    result = {'status': 'PASS', 'approval': 'NONE', 'browser': browser.version,
                              'scope': 'Aligned interpretive state switching and WebGL output only',
                              'frames': frames, 'statesSha256': sha256(
                                  (ROOT / 'studies/hongkong-w14-s7/states.json').read_bytes()).hexdigest()}
                    (OUT / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n')
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join()
    print('PASS street state comparison')


if __name__ == '__main__':
    main()
