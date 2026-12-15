"""Capture local browser evidence for the held shot-study controls."""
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
    rows = []
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=CHROME, headless=True)
                try:
                    for name, width, height in [('desktop', 1280, 800), ('mobile', 390, 844)]:
                        page = browser.new_page(viewport={'width': width, 'height': height})
                        errors = []
                        page.on('pageerror', lambda error: errors.append(str(error)))
                        page.goto(f'http://127.0.0.1:{server.server_port}/cinematic/story-cut.html')
                        page.locator('#path:not([disabled])').wait_for(timeout=60000)
                        page.locator('#path').select_option(index=target)
                        page.locator('#held').click()
                        page.locator('#video:visible').wait_for(timeout=60000)
                        for phase in ('establish', 'approach', 'hold'):
                            page.locator(f'[data-shot="{phase}"]').click()
                            page.locator('#still:visible').wait_for(timeout=60000)
                            page.wait_for_function("document.querySelector('#still').complete && document.querySelector('#still').naturalWidth > 0")
                            assert 'Proposed 2D crop' in page.locator('#media-status').inner_text()
                            assert not errors
                            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                            file = output / f'{name}-{phase}.png'
                            page.screenshot(path=str(file), full_page=True)
                            rows.append({'viewport': [width, height], 'phase': phase,
                                         'eventId': source['chapters'][target]['story'][0],
                                         'file': file.name, 'sha256': hashlib.sha256(file.read_bytes()).hexdigest(),
                                         'pageErrors': list(errors)})
                        page.close()
                    (output / 'evidence.json').write_text(json.dumps({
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
    parser.add_argument('--output', required=True, type=Path)
    capture(parser.parse_args().output)
