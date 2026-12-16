"""Capture a browser-rendered held-study dissolve at its midpoint."""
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
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=CHROME, headless=True)
                try:
                    page = browser.new_page(viewport={'width': 1280, 'height': 900})
                    errors = []
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    page.goto(f'http://127.0.0.1:{server.server_port}/cinematic/director.html?scene=w39.1-1')
                    page.locator('#review-held').click()
                    stage = page.locator('.director-stage')
                    page.wait_for_function("document.querySelector('.director-stage img')?.naturalWidth > 0")
                    rows = []
                    def save(name):
                        file = output / (name + '.png')
                        stage.screenshot(path=str(file), animations='allow')
                        rows.append({'file': file.name, 'sha256': hashlib.sha256(file.read_bytes()).hexdigest()})
                    save('before')
                    page.get_by_role('button', name='Preview recap + score').click()
                    page.locator('.director-dissolve').wait_for(timeout=25000)
                    page.locator('.director-dissolve').evaluate("""e=>{
                      const a=e.getAnimations()[0]; a.pause(); a.currentTime=275;
                    }""")
                    save('midpoint')
                    assert not errors, errors
                    page.get_by_role('button', name='Stop preview').click()
                    assert not page.locator('.director-dissolve').count()
                    evidence = {'timestampUtc': datetime.now(timezone.utc).isoformat(),
                                'browser': browser.version, 'viewport': [1280, 900],
                                'events': ['w39.1-1', 'w39.1-2'], 'midpointMs': 275,
                                'method': 'Browser animation paused at midpoint for capture',
                                'approval': 'NONE', 'rows': rows, 'pageErrors': errors}
                    (output / 'manifest.json').write_text(json.dumps(evidence, indent=2) + '\n')
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join(timeout=5)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    capture(parser.parse_args().output)
