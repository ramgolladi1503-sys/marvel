"""Capture and test the private opening overview on desktop and mobile."""
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json
import os

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/preproduction/opening-overview-qa'


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}/previs/opening-overview/index.html'
    chrome = os.environ.get('CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    results = []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=chrome, headless=True,
                args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
            try:
                for name, width, height in [('desktop', 1440, 900), ('mobile', 390, 844)]:
                    page = browser.new_page(viewport={'width': width, 'height': height}, reduced_motion='reduce')
                    errors, requests = [], []
                    page.on('request', lambda req: requests.append(req.url))
                    page.add_init_script('''(() => {
                      const play=HTMLMediaElement.prototype.play;
                      window.verifiedAudioPlays=0;
                      HTMLMediaElement.prototype.play=function(...args){
                        return play.apply(this,args).then(v=>{window.verifiedAudioPlays++;return v});
                      };
                    })()''')
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    page.goto(url)
                    page.wait_for_function('!!window.openingOverview', timeout=90000)
                    initial = page.evaluate('openingOverview.evidence()')
                    assert initial['instances'] == (3 if name == 'desktop' else 1)
                    assert initial['drawCalls'] > 0 and initial['visiblePixels'] > 100 and initial['glError'] == 0
                    page.screenshot(path=str(OUT / (name + '-overview.png')))
                    choices = page.locator('#markers button' if name == 'desktop' else '#mobile-choices button')
                    for choice in choices.all():
                        choice.click()
                        assert page.locator('#enter').is_enabled()
                        selected = page.evaluate('openingOverview.evidence()')
                        assert selected['selected'] and selected['glError'] == 0 and selected['visiblePixels'] > 100
                        page.locator('#back').click()
                        assert page.locator('#enter').is_disabled()
                    choices.first.click()
                    assert page.evaluate('window.verifiedAudioPlays') == 0
                    page.locator('#sound').click()
                    page.wait_for_function('window.verifiedAudioPlays > 0', timeout=30000)
                    page.locator('#sound').click()
                    assert page.locator('#sound').get_attribute('aria-pressed') == 'false'
                    page.screenshot(path=str(OUT / (name + '-focus.png')))
                    page.locator('#enter').click()
                    assert page.locator('#permission-dialog').is_visible()
                    assert not any('/studies/asgard-w4-9-r2/view.html' in r for r in requests)
                    page.locator('#cancel-arrival').click()
                    assert page.locator('#permission-dialog').is_hidden()
                    page.locator('#enter').click()
                    page.locator('#allow-arrival').click()
                    page.wait_for_url('**/index.html?arrival=asgard', timeout=90000)
                    page.frame_locator('#arrival-frame').locator('#status').filter(has_text='draw calls').wait_for(timeout=60000)
                    page.screenshot(path=str(OUT / (name + '-arrival.png')))
                    page.go_back()
                    page.wait_for_function("!document.querySelector('#stage').classList.contains('arrival-ready')")
                    assert not errors, errors
                    results.append({'device': name, 'viewport': [width, height], 'initial': initial,
                                    'selected': selected, 'entryAndBack': True, 'consentBeforeScene': True,
                                    'manualAudio': True, 'errors': errors})
                    page.close()
                version = browser.version
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
    files = [ROOT / 'previs/opening-overview' / f for f in
             ('worlds.json','viewer.js','index.html','style.css','arrival.html','arrival.js')]
    files += sorted(OUT.glob('*.png'))
    report = {'status': 'PASS', 'scope': 'Private overview drawing and navigation only. Visual approval pending.',
              'browser': version, 'backend': 'Chrome SwiftShader requested', 'motion': 'reduced',
              'results': results, 'sha256': {str(p.relative_to(ROOT)): digest(p) for p in files}}
    (OUT / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print('PASS opening overview desktop and mobile')


if __name__ == '__main__':
    main()
