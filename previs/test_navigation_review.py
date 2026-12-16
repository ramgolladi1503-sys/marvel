"""Exercise the private study-board router and permission gates in Chrome."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
import hashlib
import json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'docs/preproduction'
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    edges = json.loads((BASE / 'TRANSITIONS.json').read_text())
    rows, checks = [], {}
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=CHROME, headless=True)
                try:
                    page = browser.new_page(viewport={'width': 1440, 'height': 900}, reduced_motion='reduce')
                    errors = []
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    page.goto(f'http://127.0.0.1:{server.server_port}/previs/navigation-review.html')
                    page.wait_for_function("window.navReview && navReview.state()==='01' && !navReview.isBusy() && document.querySelector('#stage iframe:not(.next)')?.src.includes('/screens/01/study.html')")
                    assert '/screens/01/study.html' in page.locator('#stage iframe').get_attribute('src')
                    checks['revisedBoard'] = True
                    page.frame_locator('#stage iframe').locator('[data-edge="01-01"]').click()
                    page.wait_for_function("navReview.state()==='02' && !navReview.isBusy()")
                    page.frame_locator('#stage iframe').locator('[data-edge="02-01"]').click()
                    page.wait_for_function("navReview.state()==='03' && !navReview.isBusy()")
                    checks['renderedControls'] = True
                    assert not page.evaluate("navReview.jump('15')")
                    page.select_option('#title', 'w39.1')
                    assert not page.evaluate("navReview.jump('15')")
                    page.locator('#permissions').wait_for()
                    page.get_by_role('button', name='Cancel', exact=True).click()
                    assert page.evaluate("navReview.state()") == '03'
                    assert not page.evaluate("navReview.hasGrant('w39.1')")
                    checks['cancelPreservesStateAndPermissions'] = True

                    def permit():
                        box = page.locator('#permissions')
                        if box.is_visible():
                            for checkbox in box.locator('input[type=checkbox]').all():
                                checkbox.check()
                            box.get_by_role('button', name='Allow checked titles').click()
                            page.wait_for_function('!navReview.isBusy()')

                    def jump(target):
                        ok = page.evaluate('(id)=>navReview.jump(id)', target)
                        if not ok:
                            permit()
                        page.wait_for_function('(id)=>navReview.state()===id && !navReview.isBusy()', arg=target)

                    jump('15')
                    assert page.evaluate("navReview.hasGrant('w39.1')")
                    checks['sourcePermissionBeforeHeldBoard'] = True
                    for edge in edges:
                        jump(edge['source'])
                        ok = page.evaluate('(id)=>navReview.navigate(id)', edge['id'])
                        if not ok:
                            permit()
                        page.wait_for_function('(id)=>navReview.state()===id && !navReview.isBusy()', arg=edge['destination'])
                        rows.append({'edge': edge['id'], 'source': edge['source'],
                                     'destination': edge['destination'], 'mode': edge['mode'],
                                     'status': 'REDUCED_MOTION_ROUTING_PASS'})
                    checks['allDeclaredRoutes'] = True
                    # A selected title may only show a matching held sample or an
                    # unavailable slate, including on boards without a head tag.
                    index = json.loads((BASE / 'CINEMATIC_INDEX.json').read_text())['events']
                    policy = json.loads((ROOT / 'cinematic/art_policy.json').read_text())
                    blocked = json.loads((ROOT / 'cinematic/blocked-scenes.json').read_text())
                    for unit in (f'w{n}' for n in range(10, 18)):
                        page.select_option('#title', unit)
                        page.locator('#grant').click()
                        jump('15')
                        board = page.frame_locator('#stage iframe')
                        figure = board.locator('figure.private-study').first
                        figure.wait_for()
                        event = figure.get_attribute('data-source-event')
                        eligible = any(
                            e['unit'] == unit and e['id'] not in blocked and any(
                                a['status'] == 'HOLD_SOURCE_FIDELITY_REVIEW'
                                and a['flagReview'] == 'PASS'
                                and a['image'].startswith('docs/preproduction/cinematic-art/')
                                and '..' not in a['image'].split('/')
                                and a['sha256'] not in policy['blockedSha256']
                                and a['image'] not in policy['blockedPaths']
                                for a in e['art'])
                            for e in index.values())
                        if eligible:
                            assert event and event not in blocked and index[event]['unit'] == unit, (unit, event)
                            assert figure.locator('img').evaluate('(i) => i.complete && i.naturalWidth > 0')
                        else:
                            assert event is None and 'unavailable' in figure.inner_text()
                        board.locator('[data-edge="15-01"]').click()
                        page.wait_for_function("navReview.state()==='16' && !navReview.isBusy()")
                        jump('19')
                        assert page.frame_locator('#stage iframe').locator('figure.private-study').count() == 1
                    checks['w10ToW17SourceMatchedSamplesOrSlate'] = True
                    # Exercise non-reduced UI previews and return restoration.
                    page.uncheck('#reduced')
                    page.emulate_media(reduced_motion='no-preference')
                    jump('01')
                    assert page.evaluate("navReview.navigate('01-01')")
                    assert page.evaluate("navReview.navigate('02-01')")
                    jump('14')
                    page.select_option('#title', 'w2')
                    assert not page.evaluate("navReview.navigate('14-01')")
                    page.locator('#permissions').wait_for()
                    page.get_by_role('button', name='Cancel', exact=True).click()
                    assert page.evaluate("navReview.state()") == '14'
                    checks['animatedPreviewAndConsentCancel'] = True
                    jump('06')
                    page.frame_locator('#stage iframe').locator('[data-edge="06-02"]').focus()
                    assert page.evaluate("navReview.navigate('06-02')")
                    assert page.evaluate("navReview.navigate('07-03')")
                    assert page.locator('#stage iframe').evaluate(
                        "(f) => f.contentDocument.activeElement?.dataset.edge") == '06-02'
                    checks['restoredBoardFocus'] = True
                    page.select_option('#title', 'w1')
                    page.locator('#grant').click()
                    page.locator('#spatial').click()
                    assert page.get_by_role('link', name='Open general spatial review hub').is_visible()
                    page.locator('#spatial-links a').nth(1).wait_for()
                    links = page.locator('#spatial-links a').all()
                    assert len(links) >= 2
                    assert all('w1-' in link.inner_text() for link in links[1:])
                    checks['spatialLinksExplicit'] = True
                    assert not errors, errors
                    checks['noPageErrors'] = True
                    result = {'status': 'PASS', 'browser': browser.version, 'checks': checks,
                              'scope': 'Private study-board UI routing. No cinematic camera or production approval.',
                              'sources': {str(p.relative_to(ROOT)): sha(p) for p in [
                                  ROOT / 'previs/navigation-review.js', ROOT / 'previs/navigation-review.html',
                                  BASE / 'SCREEN_STUDIES.json', BASE / 'TRANSITIONS.json',
                                  BASE / 'CINEMATIC_INDEX.json', ROOT / 'cinematic/art_policy.json',
                                  ROOT / 'cinematic/blocked-scenes.json']},
                              'edges': rows}
                    (BASE / 'qa/NAVIGATION_REVIEW_TEST.json').write_text(json.dumps(result, indent=2) + '\n')
                    print('PASS', len(rows), 'routes', checks)
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join(timeout=5)


if __name__ == '__main__':
    main()
