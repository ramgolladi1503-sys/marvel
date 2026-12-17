"""Verify permission, camera motion and responsive framing in the scene preview."""
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json, os
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/preproduction/qa/SCENE_PREVIEW_TEST.json'


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    results = []
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(
                    executable_path=os.environ.get('CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),
                    headless=True, args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
                try:
                    base = f'http://127.0.0.1:{server.server_port}/cinematic'
                    for width, height, event in [(1440, 900, 'w39.1-1'), (390, 844, 'w14-s3')]:
                        page = browser.new_page(viewport={'width': width, 'height': height}, reduced_motion='no-preference')
                        requests, errors = [], []
                        page.on('request', lambda r: requests.append(r.url))
                        page.on('pageerror', lambda e: errors.append(str(e)))
                        page.goto(base + '/screen-composition-pilot/?event=' + event)
                        page.locator('.preview-gate button').wait_for()
                        assert not any('/studies/' in u for u in requests)
                        page.locator('.preview-gate button').click()
                        page.wait_for_function("document.querySelector('#play').disabled === false")
                        frame = page.locator('.preview-frame').content_frame
                        initial = frame.locator('canvas').evaluate('() => window.studyEvidence()')
                        assert initial['glError'] == 0 and initial['drawCalls'] > 0 and initial['visiblePixels'] > 100
                        page.get_by_role('button', name='Play shot').click()
                        page.wait_for_function("document.querySelector('.preview-frame')?.contentWindow?.studyReady")
                        page.wait_for_function("document.querySelector('output')?.textContent !== 'Progress 0%'")
                        page.get_by_role('button', name='Play / pause').click()
                        pose = page.locator('.preview-frame').content_frame.locator('canvas').evaluate('() => window.studyPose()')
                        slider = page.get_by_role('slider', name='Shot progress')
                        slider.fill('75')
                        after = page.locator('.preview-frame').content_frame.locator('canvas').evaluate('() => window.studyPose()')
                        assert pose != after
                        page.get_by_role('button', name='Back', exact=True).click()
                        page.get_by_role('button', name='Restored scene').click()
                        page.wait_for_function("document.querySelector('.preview-frame')?.contentWindow?.studyReady")
                        page.get_by_text('Restored camera frame').wait_for()
                        restored = page.locator('.preview-frame').content_frame.locator('canvas').evaluate('() => window.studyPose()')
                        assert restored == after, (restored, after)
                        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                        assert not errors, errors
                        results.append({'viewport': [width, height], 'event': event, 'evidence': initial,
                                        'seekMoved': True, 'cameraRestored': True, 'permissionBeforeGeometry': True})
                        page.close()
                    page = browser.new_page(reduced_motion='reduce')
                    page.goto(base + '/screen-composition-scenes/?screen=18&event=w14-s7')
                    page.locator('.preview-gate button').click()
                    page.get_by_role('button', name='Street reassembling').wait_for()
                    page.wait_for_function("!Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='Street reassembling')?.disabled")
                    page.get_by_role('button', name='Street reassembling').click()
                    page.wait_for_function("document.querySelector('.preview-frame').contentWindow.studyState()==='reassembling'")
                    page.get_by_role('button', name='Rebuilt street').click()
                    page.wait_for_function("document.querySelector('.preview-frame').contentWindow.studyState()==='rebuilt'")
                    page.close()
                    page = browser.new_page()
                    page.goto(base + '/screen-composition-scenes/?screen=16&event=w999-1')
                    page.get_by_text('Geometry unavailable · event remains held').wait_for()
                    assert page.locator('.preview-frame').count() == 0
                    page.close()
                    version = browser.version
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join()
    files = ['cinematic/scene-preview.js', 'cinematic/scene-preview-map.json',
             'cinematic/screen-composition-pilot/pilot.js', 'cinematic/screen-composition-scenes/app.js']
    OUT.write_text(json.dumps({'status': 'PASS', 'approval': 'NONE', 'browser': version,
                               'results': results, 'unavailableSlate': True, 'stateComparison': True,
                               'sources': {f: sha256((ROOT / f).read_bytes()).hexdigest() for f in files}}, indent=2) + '\n')
    print('PASS scene preview')


if __name__ == '__main__':
    main()
