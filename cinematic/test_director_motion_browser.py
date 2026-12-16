"""Verify opt-in held motion in the timed director preview."""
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
                    page.on('pageerror', lambda e: errors.append(str(e)))
                    page.goto(url)
                    page.locator('#review-held').wait_for(timeout=60000)
                    page.locator('#review-held').click()
                    page.get_by_role('button', name='Preview shot + score').click()
                    page.locator('video.preview').wait_for(timeout=30000)
                    page.wait_for_function("document.querySelector('video.preview')?.currentTime > .1")
                    assert page.locator('video.preview').evaluate('(v) => v.muted')
                    page.get_by_role('button', name='Stop preview').click()
                    assert not page.locator('video.preview').count()
                    assert page.locator('img.preview').count() == 1
                    assert not errors, errors
                    page.goto(url.replace('w39.1-1', 'w39.1-2'))
                    page.locator('#review-held').click()
                    page.get_by_role('button', name='Preview shot + score').click()
                    page.wait_for_function("document.querySelector('img.preview')?.getAnimations().length > 0")
                    assert 'Full-frame 2D framing proposal' in page.locator('#preview-status').inner_text()
                    page.get_by_role('button', name='Stop preview').click()
                    page.goto(url.replace('w39.1-1', 'w1-1'))
                    page.get_by_role('heading', name='Iron Man (2008 film)').wait_for(timeout=30000)
                    page.locator('#review-held').click()
                    page.get_by_role('button', name='Preview shot + score').click()
                    page.wait_for_function("document.querySelector('img.preview')?.getAnimations().length > 0")
                    assert 'camera proposal · 2d still crop' in page.locator('.sheet').filter(has_text='Camera proposal').inner_text().lower()
                    assert '2D still-crop proposal' in page.locator('#preview-status').inner_text()
                    keyframes=page.locator('img.preview').evaluate("img => img.getAnimations()[0].effect.getKeyframes()")
                    assert any('translate(3%' in frame['transform'] for frame in keyframes)
                    page.get_by_role('button', name='Stop preview').click()
                    reduced = browser.new_page(reduced_motion='reduce')
                    reduced.goto(url.replace('w39.1-1', 'w1-1'))
                    reduced.get_by_role('heading', name='Iron Man (2008 film)').wait_for(timeout=30000)
                    reduced.locator('#review-held').click()
                    reduced.get_by_role('button', name='Preview shot + score').click()
                    reduced.wait_for_timeout(800)
                    assert not reduced.locator('video.preview').count()
                    assert reduced.locator('img.preview').evaluate('img => img.getAnimations().length') == 0
                    reduced.get_by_role('button', name='Stop preview').click()
                    print('PASS: held muted motion, stop restores still, reduced motion respected')
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join(timeout=5)


if __name__ == '__main__':
    run()
