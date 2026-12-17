"""Verify a local diorama revision in real software WebGL."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
from threading import Thread

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    p = argparse.ArgumentParser()
    p.add_argument('folder')
    a = p.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9_-]+', a.folder):
        raise ValueError('Invalid revision folder')
    folder = ROOT / 'assets/dioramas' / a.folder
    status = json.loads((folder / 'render-status.json').read_text())
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT))) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=os.environ.get(
                    'CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),
                    headless=True, args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
                try:
                    page = browser.new_page(viewport={'width': 1280, 'height': 800})
                    page.goto(f'http://127.0.0.1:{server.server_port}/diorama/view.html?id={a.folder}')
                    page.wait_for_function('window.dioramaReady', timeout=120000)
                    first = page.evaluate('dioramaEvidence()')
                    pick = page.evaluate('dioramaPick(.5,.5)')
                    page.locator('#play').click()
                    page.wait_for_timeout(900)
                    moving = page.evaluate('dioramaEvidence()')
                    page.locator('#play').click()
                    assert first['drawCalls'] > 0 and first['visiblePixels'] > 100
                    assert moving['glError'] == first['glError'] == 0
                    assert sum((x-y)**2 for x,y in zip(first['eye'], moving['eye'])) > .0001
                    assert pick is not None
                    report = {'sourceId': status['sourceId'], 'browser': browser.version,
                              'scope': 'Geometry playback and picking only', 'initial': first,
                              'playing': moving, 'centerPick': pick, 'productionApproved': False}
                finally:
                    browser.close()
        finally:
            server.shutdown()
    out = ROOT / 'docs/preproduction/qa' / (a.folder + '-interaction.json')
    out.write_text(json.dumps(report, indent=2) + '\n')
    print('PASS', a.folder, 'draw calls', first['drawCalls'], 'pick', pick)


if __name__ == '__main__':
    main()
