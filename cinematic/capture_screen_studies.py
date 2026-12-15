"""Capture actual local Chrome screenshots of private screen studies."""
import argparse
from datetime import datetime, timezone
from functools import partial
import hashlib
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from test_motion_browser import ROOT, CHROME, QuietHandler

BASE = ROOT / 'docs/preproduction'
OUT = BASE / 'screen-studies-qa'


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def capture(output):
    manifest = json.loads((BASE / 'SCREEN_STUDIES.json').read_text())
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=CHROME, headless=True)
                try:
                    page = browser.new_page(device_scale_factor=1)
                    errors = []
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    for screen in manifest['screens']:
                        sid = screen['screen']
                        board = BASE / 'screens' / sid / 'study.html'
                        for device, width, height in [('desktop', 1440, 900), ('mobile', 390, 844)]:
                            page.set_viewport_size({'width': width, 'height': height})
                            page.goto(f'http://127.0.0.1:{server.server_port}/docs/preproduction/screens/{sid}/study.html',
                                      wait_until='load')
                            page.wait_for_function('Array.from(document.images).every(i => i.complete)')
                            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (sid, device, 'overflow')
                            assert page.evaluate('Array.from(document.images).every(i => i.naturalWidth > 0)'), (sid, device, 'image')
                            edges = page.locator('[data-edge]').evaluate_all('(nodes) => nodes.map(n => n.dataset.edge)')
                            assert set(edges) == {e['id'] for e in screen['edges']}, (sid, device, 'edges')
                            assert not errors, errors
                            name = f'{sid}-{device}.png'
                            page.screenshot(path=str(output / name), full_page=True)
                            rows.append({'screen': sid, 'device': device, 'viewport': [width, height],
                                         'screenshot': name, 'sha256': sha(output / name),
                                         'boardSha256': sha(board), 'status': 'PRIVATE_REVIEW_CAPTURE'})
                    evidence = {'version': 1, 'timestampUtc': datetime.now(timezone.utc).isoformat(),
                                'browser': browser.version, 'approval': 'NONE', 'rows': rows}
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join(timeout=5)
    (output / 'manifest.json').write_text(json.dumps(evidence, indent=2) + '\n')
    print(f'PASS: {len(rows)} real browser captures')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=OUT)
    capture(parser.parse_args().output)
