"""Capture an actual local Chrome screenshot of a playing held study."""
import argparse
from datetime import datetime, timezone
from functools import partial
import hashlib
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from test_motion_browser import CHROME, ROOT, QuietHandler


def capture(output):
    output.mkdir(parents=True, exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path=CHROME, headless=True)
                try:
                    page = browser.new_page(viewport={'width': 1280, 'height': 800}, device_scale_factor=1)
                    errors = []
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    page.goto(f'http://127.0.0.1:{server.server_port}/cinematic/motion.html')
                    page.locator('#studies:not([disabled])').wait_for(timeout=60000)
                    video = page.locator('#player')
                    before = video.evaluate('(v) => ({paused:v.paused, autoplay:v.autoplay})')
                    assert before == {'paused': True, 'autoplay': False}
                    video.evaluate('(v) => v.play()')
                    page.wait_for_function("document.querySelector('#player').currentTime > 1")
                    playback = video.evaluate('''(v) => ({currentTime:v.currentTime,
                      videoWidth:v.videoWidth, videoHeight:v.videoHeight, duration:v.duration,
                      paused:v.paused})''')
                    event = page.locator('#studies option:checked').inner_text().split(' · ')[0]
                    screenshot = output / 'viewer-chrome.png'
                    page.screenshot(path=str(screenshot), full_page=True)
                    if errors:
                        raise ValueError('Browser errors: ' + str(errors))
                    manifest = json.loads((ROOT / 'docs/preproduction/cinematic-motion/manifest.json').read_text())
                    clip = next(row for row in manifest['rows'] if row['eventId'] == event)
                    evidence = {
                        'status': 'PASS', 'timestampUtc': datetime.now(timezone.utc).isoformat(),
                        'browser': browser.version, 'viewport': {'width': 1280, 'height': 800, 'deviceScaleFactor': 1},
                        'fullPageScreenshot': True, 'eventId': event, 'beforePlayback': before,
                        'observedPlayback': playback, 'clipSha256': clip['clipSha256'],
                        'screenshot': screenshot.name,
                        'screenshotSha256': hashlib.sha256(screenshot.read_bytes()).hexdigest(),
                        'pageErrors': errors, 'approval': 'HOLD_SOURCE_FIDELITY_REVIEW'
                    }
                    (output / 'viewer-chrome.json').write_text(json.dumps(evidence, indent=2) + '\n')
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join(timeout=5)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='Local evidence directory')
    capture(parser.parse_args().output)
