"""Capture local Chrome evidence of the private story review."""
import argparse
from datetime import datetime, timezone
from functools import partial
import hashlib
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from test_motion_browser import ROOT, CHROME, QuietHandler


def capture(output):
    output.mkdir(parents=True, exist_ok=True)
    source = json.loads((ROOT / 'docs/preproduction/CINEMATIC_INDEX.json').read_text())
    target = next(i for i, c in enumerate(source['chapters']) if c['id'] == 'w39.1')
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=CHROME, headless=True)
                try:
                    rows = []
                    for name, size in [('desktop', (1280, 800)), ('mobile', (390, 844))]:
                        page = browser.new_page(viewport=dict(zip(('width', 'height'), size)))
                        errors = []
                        page.on('pageerror', lambda error: errors.append(str(error)))
                        page.goto(f'http://127.0.0.1:{server.server_port}/cinematic/story-cut.html')
                        page.locator('#path:not([disabled])').wait_for(timeout=60000)
                        page.locator('#path').select_option(index=target)
                        page.locator('#held').click()
                        video = page.locator('#video')
                        video.wait_for(state='visible', timeout=60000)
                        video.evaluate('(v) => v.play()')
                        page.wait_for_function("document.querySelector('#video').currentTime > .3")
                        video.evaluate('(v) => v.pause()')
                        page.locator('#reveal').click()
                        assert page.locator('#beat').is_visible() and not errors
                        screenshot = output / f'story-cut-{name}.png'
                        page.screenshot(path=str(screenshot), full_page=True)
                        rows.append({'viewport': {'width': size[0], 'height': size[1]},
                                     'screenshot': screenshot.name,
                                     'sha256': hashlib.sha256(screenshot.read_bytes()).hexdigest(),
                                     'eventId': source['chapters'][target]['story'][0],
                                     'videoPaused': video.evaluate('(v) => v.paused'),
                                     'pageErrors': errors})
                        page.close()
                    (output / 'story-cut-evidence.json').write_text(json.dumps({
                        'timestampUtc': datetime.now(timezone.utc).isoformat(),
                        'browser': browser.version, 'approval': 'NONE', 'rows': rows
                    }, indent=2) + '\n')
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join(timeout=5)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    capture(parser.parse_args().output)
