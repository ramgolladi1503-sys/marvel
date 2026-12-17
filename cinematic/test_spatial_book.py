"""Verify source-gated spatial evidence in the private production review."""
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json
import os

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/preproduction/qa/SPATIAL_BOOK_SMOKE.json'
EVENTS = ('w6-s3', 'w18-s1', 'w4-s3', 'w14-s5', 'w18-s3', 'w18-s6', 'w18-s7', 'w18-s5', 'w6-s7', 'w18-s2', 'w18-11', 'w22-3', 'w22-4', 'w14-s7', 'w14-s6', 'w6-9', 'w14-s4', 'w39.1-4', 'w14-3', 'w39.1-s1', 'w1-s1', 'w14-s2', 'w39.1-1', 'w14-s3', 'w61-s1', 'w52.8-s1', 'w18-1', 'w6-8', 'w22-s4', 'w4-9')


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def digest(path):
    return sha256((ROOT / path).read_bytes()).hexdigest()


def main():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    rows = []
    chrome = os.environ.get('CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=chrome, headless=True)
            try:
                for event in EVENTS:
                    page = browser.new_page()
                    errors, requests = [], []
                    page.on('pageerror', lambda e: errors.append(str(e)))
                    page.on('request', lambda r: requests.append(r.url))
                    page.goto(f'http://127.0.0.1:{server.server_port}/cinematic/production-review.html?event={event}')
                    page.wait_for_function("document.querySelector('#allow').disabled === false && document.querySelector('#path').options.length > 0")
                    assert not any('/production-review/paths/' in url for url in requests)
                    page.locator('#allow').click()
                    page.wait_for_function('(id) => document.querySelector("#heading").textContent.startsWith(id+" ·")', arg=event)
                    buttons = page.locator('#spatial button')
                    assert buttons.count() >= 3, event
                    buttons.first.click()
                    page.wait_for_function("!document.querySelector('#image').hidden && document.querySelector('#image').naturalWidth > 0")
                    assert page.locator('#spatial a').filter(has_text='Camera contract').count() == 1
                    assert not errors, errors
                    rows.append({'eventId': event, 'frameButtons': buttons.count(), 'consent': True, 'imageDecoded': True})
                    page.close()
                version = browser.version
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
    result = {'status': 'PASS', 'scope': 'Source gating and stored spatial frame display only',
              'browser': version, 'events': rows,
              'sources': {p: digest(p) for p in ('cinematic/production-review.js',
                           'docs/preproduction/production-review/catalog.json')}}
    OUT.write_text(json.dumps(result, indent=2) + '\n')
    print('PASS', len(rows), 'source-gated spatial events')


if __name__ == '__main__':
    main()
