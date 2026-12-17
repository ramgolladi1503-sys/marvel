"""Check held artwork in the local review viewer and capture actual browser frames."""
import argparse
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('batch')
    args = parser.parse_args()
    if not args.batch.startswith('next-art-wave-') or '/' in args.batch:
        raise ValueError('Expected a checkpoint batch name')
    folder = ROOT / 'docs/preproduction/nonproduction-art-checkpoints' / args.batch
    records = json.loads((folder / 'manifest.json').read_text())['records']
    index = json.loads((ROOT / 'docs/preproduction/CHECKPOINT_REVIEW_INDEX.json').read_text())
    indexed = {r['id']: r for r in index['records']}
    out = ROOT / 'docs/preproduction/qa' / args.batch
    out.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    results = []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.environ.get(
                'CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),
                headless=True)
            try:
                for width, height in [(1440, 900), (390, 844)]:
                    page = browser.new_page(viewport={'width': width, 'height': height})
                    try:
                        for record in records:
                            eid = record['id']
                            assert indexed[eid]['sha256'] == record['sha256']
                            assert sha256((folder / record['filename']).read_bytes()).hexdigest() == record['sha256']
                            page.goto(f'http://127.0.0.1:{server.server_port}/cinematic/checkpoint-review.html?scene={eid}')
                            page.wait_for_function("""id => document.querySelector('#status').textContent.startsWith(id + ' ·') &&
                                !document.querySelector('#play').disabled && document.querySelector('#still').naturalWidth > 0""", arg=eid)
                            page.locator('#reveal').click()
                            assert page.locator('#beat').is_visible()
                            page.locator('#play').click()
                            assert page.locator('#still').evaluate('(el) => el.getAnimations().length > 0')
                            page.locator('#stop').click()
                            page.locator('#reveal').click()
                            shot = out / f'{eid}-{width}.png'
                            page.screenshot(path=str(shot), full_page=True)
                            results.append({'eventId': eid, 'viewport': [width, height],
                                'imageSha256': record['sha256'], 'screenshot': shot.name,
                                'screenshotSha256': sha256(shot.read_bytes()).hexdigest(),
                                'imageLoaded': True, 'reveal': True, 'animation': True})
                    finally:
                        page.close()
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
    (out / 'report.json').write_text(json.dumps({'scope': 'Held 2D playback only',
        'productionApproval': False, 'results': results}, indent=2) + '\n')
    print(f'PASS {len(results)} browser checks')


if __name__ == '__main__':
    main()
