"""Verify source-ordered story review in local Chrome."""
from functools import partial
from http.server import ThreadingHTTPServer
import json
from threading import Thread
from playwright.sync_api import sync_playwright
from test_motion_browser import ROOT, CHROME, QuietHandler


def run():
    source = json.loads((ROOT / 'docs/preproduction/CINEMATIC_INDEX.json').read_text())
    chapters = source['chapters']
    target = next(i for i, c in enumerate(chapters) if c['id'] == 'w39.1')
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=CHROME, headless=True)
                try:
                    page = browser.new_page(viewport={'width': 1280, 'height': 800})
                    errors = []
                    page.on('pageerror', lambda e: errors.append(str(e)))
                    page.goto(f'http://127.0.0.1:{server.server_port}/cinematic/story-cut.html')
                    page.locator('#path:not([disabled])').wait_for(timeout=60000)
                    assert page.locator('#path option').count() == len(chapters)
                    page.locator('#path').select_option(index=target)
                    assert page.locator('#event option').count() == len(chapters[target]['story'])
                    assert page.locator('#previous').is_disabled()
                    assert not page.locator('#beat').is_visible()
                    assert not page.locator('#video').is_visible()
                    page.locator('#reveal').click()
                    assert source['events'][chapters[target]['story'][0]]['detail'] in page.locator('#beat').inner_text()
                    page.locator('#held').click()
                    page.locator('#video:visible').wait_for(timeout=60000)
                    assert page.locator('#video').evaluate('(v) => v.paused && !v.autoplay')
                    page.locator('[data-shot="approach"]').click()
                    page.locator('#still:visible').wait_for(timeout=60000)
                    assert 'Proposed 2D crop' in page.locator('#media-status').inner_text()
                    page.locator('[data-shot="hold"]').click()
                    page.locator('#still:visible').wait_for(timeout=60000)
                    page.locator('#motion-study').click()
                    page.locator('#video:visible').wait_for(timeout=60000)
                    page.locator('#video').evaluate('(v) => v.play()')
                    page.wait_for_function("document.querySelector('#video').currentTime > .2")
                    page.locator('#next').click()
                    assert not page.locator('#beat').is_visible()
                    assert page.locator('#previous').is_enabled()
                    page.locator('#observations').click()
                    assert page.locator('#event option').count() == len(chapters[target]['observations'])
                    page.locator('#held').click()
                    assert not page.locator('#video').is_visible()
                    still_path = next(i for i, c in enumerate(chapters) if c['id'] == 'w79.1')
                    page.locator('#path').select_option(index=still_path)
                    beat_index = chapters[still_path]['story'].index('w79.1-4')
                    page.locator('#event').select_option(index=beat_index)
                    page.locator('#held').click()
                    page.locator('#still:visible').wait_for(timeout=60000)
                    page.locator('#frame-preview').click()
                    assert '2D framing' in page.locator('#media-status').inner_text()
                    page.locator('#score').click()
                    page.get_by_role('button', name='Stop proposed score').wait_for(timeout=60000)
                    page.locator('#next').click()
                    assert page.get_by_role('button', name='Play proposed score').count() == 1
                    page.locator('#held').click()
                    page.locator('#path').select_option(index=len(chapters) - 1)
                    assert page.locator('#event option').count() == len(chapters[-1]['story'])
                    assert not errors, errors
                    mobile = browser.new_page(viewport={'width': 390, 'height': 844})
                    mobile.goto(f'http://127.0.0.1:{server.server_port}/cinematic/story-cut.html')
                    mobile.locator('#path:not([disabled])').wait_for(timeout=60000)
                    assert mobile.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    print(f'PASS: {len(chapters)} paths, source order, reveals, held playback and mobile width')
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join(timeout=5)


if __name__ == '__main__':
    run()
