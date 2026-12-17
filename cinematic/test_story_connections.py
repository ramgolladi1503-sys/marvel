"""Check source relationship permissions and cancellation across titles."""
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json, os
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/preproduction/qa/STORY_CONNECTION_TEST.json'


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(
                    executable_path=os.environ.get('CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),
                    headless=True, args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
                try:
                    page = browser.new_page(reduced_motion='reduce')
                    requests, errors = [], []
                    page.on('request', lambda r: requests.append(r.url))
                    page.on('pageerror', lambda e: errors.append(str(e)))
                    base = f'http://127.0.0.1:{server.server_port}/cinematic'
                    page.goto(base + '/screen-composition-discovery/?screen=20&route=w6&event=w6-9')
                    page.get_by_role('button', name='Allow The Avengers', exact=False).click()
                    assert not any('/scene-links/' in u for u in requests)
                    page.get_by_role('button', name='Allow', exact=True).click()
                    row = page.locator('.connection-list .row').filter(has_text='Spider-Man: Homecoming')
                    row.wait_for()
                    assert any('/scene-links/w6.json' in u for u in requests)
                    row.get_by_role('button', name='Follow connection').click()
                    page.wait_for_url('**/screen-composition-routes/**')
                    assert not any('/scene-links/w16.json' in u for u in requests)
                    page.get_by_role('button', name='Cancel / restore').click()
                    page.wait_for_url('**/screen-composition-discovery/**')
                    row = page.locator('.connection-list .row').filter(has_text='Spider-Man: Homecoming')
                    row.wait_for()
                    row.get_by_role('button', name='Follow connection').click()
                    page.get_by_role('button', name='Allow', exact=True).click()
                    page.wait_for_url('**/screen-composition-pilot/**')
                    page.locator('#preview').get_by_text('Geometry unavailable · event remains held').wait_for()
                    assert not errors, errors
                    result = {'status': 'PASS', 'approval': 'NONE', 'browser': browser.version,
                              'sourceGate': True, 'crossTitleCancelRestored': True, 'unbuiltTargetHeld': True,
                              'sourceSha256': sha256((ROOT / 'data/R15_scene_contracts.json').read_bytes()).hexdigest()}
                    OUT.write_text(json.dumps(result, indent=2) + '\n')
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join()
    print('PASS story connections')


if __name__ == '__main__':
    main()
