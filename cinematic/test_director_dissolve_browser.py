"""Check real timed transitions and reduced-motion behavior in the director desk."""
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright
from test_motion_browser import ROOT, CHROME, QuietHandler


def run():
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=CHROME, headless=True)
                try:
                    url = f'http://127.0.0.1:{server.server_port}/cinematic/director.html?scene=w39.1-1'
                    page = browser.new_page()
                    errors = []
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    page.goto(url)
                    page.locator('#review-held').click()
                    page.locator('img.preview').wait_for(timeout=60000)
                    page.wait_for_function("document.querySelector('img.preview').naturalWidth > 0")
                    page.wait_for_timeout(700)
                    page.get_by_role('button', name='Preview recap + score').click()
                    page.locator('.director-dissolve').wait_for(timeout=20000)
                    assert page.locator('.director-dissolve').get_attribute('aria-hidden') == 'true'
                    page.get_by_role('button', name='Stop preview').click()
                    assert not page.locator('.director-dissolve').count()
                    assert not errors, errors
                    reduced = browser.new_page(reduced_motion='reduce')
                    reduced.goto(url)
                    reduced.locator('#review-held').click()
                    reduced.get_by_role('button', name='Preview recap + score').click()
                    reduced.wait_for_function("document.querySelector('#preview-status')?.textContent.includes('w39.1-2')", timeout=20000)
                    assert not reduced.locator('.director-dissolve').count()
                    reduced.get_by_role('button', name='Stop preview').click()
                    print('PASS: timed dissolve, stop cleanup and reduced-motion cut')
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join(timeout=5)


if __name__ == '__main__':
    run()
