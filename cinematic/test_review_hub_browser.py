"""Check the local review hub and optionally capture browser evidence."""
import argparse
from functools import partial
import hashlib
from http.server import ThreadingHTTPServer
import json
from threading import Thread

from playwright.sync_api import sync_playwright
from test_motion_browser import CHROME, ROOT, QuietHandler


def run(capture=False):
    output = ROOT / 'docs/preproduction/cinematic-qa'
    coverage = json.loads((ROOT / 'docs/preproduction/CINEMATIC_COVERAGE.json').read_text())
    rows = []
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path=CHROME, headless=True)
                try:
                    for width, height in ((1440, 900), (390, 844)):
                        page = browser.new_page(viewport={'width': width, 'height': height}, reduced_motion='reduce')
                        errors = []
                        page.on('pageerror', lambda error: errors.append(str(error)))
                        page.goto(f'http://127.0.0.1:{server.server_port}/cinematic/review.html')
                        page.get_by_text('Counts from the current local coverage report.', exact=False).wait_for()
                        assert page.locator('.metric').count() == 4
                        assert f"{coverage['eventsWithDiorama']} / {coverage['events']}" in page.locator('#metrics').inner_text()
                        assert page.locator('.card').count() == 9
                        spatial = page.locator('.card[href="../spatial/index.html"]')
                        assert spatial.count() == 1
                        assert 'scoped WebGL evidence' in spatial.inner_text()
                        for link in page.locator('.card').all():
                            response = page.request.get(f"http://127.0.0.1:{server.server_port}/cinematic/{link.get_attribute('href')}")
                            assert response.ok, link.get_attribute('href')
                        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
                        assert not errors, errors
                        row = {'width': width, 'height': height, 'pageErrors': errors}
                        if capture:
                            name = f'review-hub-{width}.png'
                            data = page.screenshot(path=str(output / name), full_page=True)
                            row.update(screenshot=name, sha256=hashlib.sha256(data).hexdigest())
                        rows.append(row)
                        page.close()
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join(timeout=5)
    if capture:
        (output / 'review-hub-evidence.json').write_text(json.dumps({'status': 'PASS', 'scope': 'Local hub only', 'rows': rows}, indent=2) + '\n')
    print('PASS: review hub desktop, mobile, coverage and links')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    run(parser.parse_args().capture)
