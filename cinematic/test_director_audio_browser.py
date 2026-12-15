"""Local Chrome smoke test for opt-in scene effects. Run with .venv Python."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
import os

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CHROME = os.environ.get(
    'LOREVERSE_CHROME',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
)


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def run():
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path=CHROME, headless=True)
                try:
                    page = browser.new_page()
                    errors = []
                    effects = []
                    page.on('pageerror', lambda error: errors.append(str(error)))

                    def record(request):
                        path = urlsplit(request.url).path
                        if '/cinematic-sfx/' in path and path.endswith('.wav'):
                            effects.append(path)

                    page.on('request', record)
                    page.goto(f'http://127.0.0.1:{server.server_port}/cinematic/director.html')
                    toggle = page.locator('#review-sfx')
                    toggle.wait_for(state='visible', timeout=60000)
                    page.wait_for_function("!document.querySelector('#review-sfx').disabled")
                    reveal = page.get_by_role('button', name='Reveal story beat')
                    reveal.wait_for(state='visible', timeout=60000)
                    assert toggle.inner_text() == 'Scene sound off'
                    assert not page.locator('#revealed-beat').is_visible()
                    reveal.click()
                    assert page.locator('#revealed-beat').is_visible()
                    assert not effects, 'Effects must not load while disabled'

                    toggle.click()
                    assert toggle.get_attribute('aria-pressed') == 'true'
                    assert not effects, 'Enabling alone must not start effects'
                    page.get_by_role('button', name='Reveal story beat').click()
                    page.wait_for_function('true')
                    page.wait_for_timeout(500)
                    assert effects, 'Reveal should request the selected effect'

                    # Exercise the failure path without relying on browser audio policy.
                    page.evaluate("""() => {
                      HTMLMediaElement.prototype.play = function() {
                        return Promise.reject(new Error('test playback failure'));
                      };
                    }""")
                    page.get_by_role('button', name='Play scene sound').click()
                    page.wait_for_function(
                        "document.querySelector('#sfx-status').textContent.includes('could not play')"
                    )
                    toggle.click()
                    assert toggle.get_attribute('aria-pressed') == 'false'
                    assert page.get_by_role('button', name='Play scene sound').count() == 0
                    assert not errors, errors
                    print('PASS: default off, reveal, effect request, failure recovery, disable')
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join(timeout=5)


if __name__ == '__main__':
    run()
