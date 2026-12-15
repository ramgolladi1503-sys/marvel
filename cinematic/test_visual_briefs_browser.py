"""Smoke-test private proposal and manual-review labels in local Chrome."""
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright
from test_director_audio_browser import CHROME, ROOT, QuietHandler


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
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    base = f'http://127.0.0.1:{server.server_port}/cinematic/director.html'
                    page.goto(base + '?scene=w39.4-6', wait_until='domcontentloaded')
                    page.get_by_text('Private visual proposal', exact=True).wait_for(timeout=60000)
                    page.goto(base + '?scene=w39.5-4', wait_until='domcontentloaded')
                    page.get_by_text('Visual direction · manual review', exact=True).wait_for(timeout=60000)
                    assert not errors, errors
                    print('PASS: private proposal and manual review labels')
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join(timeout=5)


if __name__ == '__main__':
    run()
