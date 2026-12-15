"""Local Chrome smoke test for held motion studies. Run with .venv Python."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json
import os

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CHROME = os.environ.get('LOREVERSE_CHROME', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def run():
    manifest = json.loads((ROOT / 'docs/preproduction/cinematic-motion/manifest.json').read_text())
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path=CHROME, headless=True)
                try:
                    page = browser.new_page()
                    errors = []
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    page.goto(f'http://127.0.0.1:{server.server_port}/cinematic/motion.html')
                    page.locator('#studies:not([disabled])').wait_for(timeout=60000)
                    assert page.locator('#studies option').count() == len(manifest['rows'])
                    for index, row in enumerate(manifest['rows']):
                        page.locator('#studies').select_option(index=index)
                        video = page.locator('#player')
                        assert video.evaluate('(v) => v.paused && !v.autoplay')
                        assert row['eventId'] in page.locator('#title').inner_text()
                        assert page.locator('#director').get_attribute('href') == (
                            'director.html?scene=' + row['eventId'])
                        video.evaluate('(v) => v.play()')
                        page.wait_for_function("document.querySelector('#player').currentTime > 0.2", timeout=20000)
                        assert video.evaluate('(v) => v.videoWidth') == row['width']
                        assert video.evaluate('(v) => v.videoHeight') == row['height']
                        assert 'Playing held study' in page.locator('#status').inner_text()
                        video.evaluate('(v) => v.pause()')
                    assert not errors, errors
                    print(f"PASS: {len(manifest['rows'])} real clips played, dimensions and links verified, no autoplay")
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join(timeout=5)


if __name__ == '__main__':
    run()
