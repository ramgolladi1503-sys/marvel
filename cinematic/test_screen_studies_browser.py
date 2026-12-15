"""Check private screen studies, navigation edges and the camera control."""
from functools import partial
from http.server import ThreadingHTTPServer
import json
from threading import Thread
from playwright.sync_api import sync_playwright
from test_motion_browser import ROOT, CHROME, QuietHandler


def run():
    manifest = json.loads((ROOT / 'docs/preproduction/SCREEN_STUDIES.json').read_text())
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=CHROME, headless=True)
                try:
                    page = browser.new_page(viewport={'width': 1280, 'height': 800})
                    errors = []
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    page.goto(f'http://127.0.0.1:{server.server_port}/cinematic/screen-studies.html')
                    page.locator('#screen:not([disabled])').wait_for(timeout=60000)
                    assert page.locator('#screen option').count() == 36
                    assert sum(len(s['edges']) for s in manifest['screens']) == 107
                    page.locator('#screen').select_option(index=14)
                    board = page.frame_locator('#board')
                    board.locator('.private-study img').wait_for()
                    board.locator('[data-edge="15-01"]').click()
                    page.wait_for_function("document.querySelector('#screen').selectedIndex === 15")
                    board.locator('#fv-play').click()
                    page.wait_for_function("Number(document.querySelector('#board').contentDocument.querySelector('#fv-timeline').value) > 0")
                    board.locator('#fv-pause').click()
                    assert board.locator('.private-study img').evaluate("(img) => img.style.transform.length > 0")
                    page.locator('#mobile').click()
                    assert page.locator('#mobile').get_attribute('aria-pressed') == 'true'
                    assert page.locator('#board').evaluate('(f) => f.offsetWidth') == 390
                    mobile = browser.new_page(viewport={'width': 390, 'height': 844})
                    mobile.goto(f'http://127.0.0.1:{server.server_port}/docs/preproduction/screens/24/study.html')
                    panel = mobile.get_by_label('Artifact history')
                    assert panel.get_attribute('tabindex') == '0'
                    assert panel.evaluate('(p) => p.scrollHeight <= p.clientHeight + 1')
                    mobile.close()
                    page.locator('#screen').select_option(index=35)
                    assert page.locator('#next').is_disabled()
                    assert not errors, errors
                    print('PASS: 36 screen studies, 107 edges, navigation, camera and mobile frame')
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join(timeout=5)


if __name__ == '__main__':
    run()
