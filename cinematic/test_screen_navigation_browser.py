"""Exercise every declared screen choice in the private review viewer."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    screens = json.loads((ROOT / 'docs/preproduction/SCREEN_STUDIES.json').read_text())['screens']
    ids = {s['screen'] for s in screens}
    if len(ids) != 36 or sum(len(s['edges']) for s in screens) != 107:
        raise ValueError('Unexpected screen or edge count')
    results = []
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT))) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=os.environ.get(
                    'CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),
                    headless=True)
                try:
                    for device in ('desktop', 'mobile'):
                        page = browser.new_page(viewport={'width': 1440, 'height': 900})
                        try:
                            page.goto(f'http://127.0.0.1:{server.server_port}/cinematic/screen-studies.html')
                            page.locator('#screen:not([disabled])').wait_for()
                            page.locator('#' + device).click()
                            page.evaluate("""() => {
                              window.testEdges = [];
                              window.addEventListener('message', e => {
                                if (e.origin === location.origin && e.data?.type === 'loreverse-edge')
                                  window.testEdges.push(e.data.id);
                              });
                            }""")
                            board = page.frame_locator('#board')
                            for index, screen in enumerate(screens):
                                for edge in screen['edges']:
                                    target = str(edge['target']).zfill(2)
                                    row = {'device': device, 'screen': screen['screen'],
                                           'edge': edge['id'], 'expected': target}
                                    try:
                                        if target not in ids:
                                            raise ValueError('Unknown target')
                                        page.locator('#screen').select_option(index=index)
                                        page.wait_for_function("""id => {
                                          const d = document.querySelector('#board').contentDocument;
                                          return d?.readyState === 'complete' &&
                                            d.location.pathname.endsWith('/' + id + '/study.html');
                                        }""", arg=screen['screen'], timeout=10000)
                                        before = page.evaluate('window.testEdges.length')
                                        board.locator('[data-edge="' + edge['id'] + '"]').click(timeout=5000)
                                        page.wait_for_function("""n => window.testEdges.length > n""",
                                                               arg=before, timeout=5000)
                                        actual_edge = page.evaluate('window.testEdges.at(-1)')
                                        observed = page.locator('#screen option:checked').inner_text().split()[-1]
                                        row.update(observed=observed, emitted=actual_edge)
                                        if actual_edge != edge['id'] or observed != target:
                                            raise AssertionError('Unexpected edge or destination')
                                        page.wait_for_function("""id => {
                                          const d = document.querySelector('#board').contentDocument;
                                          return d?.readyState === 'complete' &&
                                            d.location.pathname.endsWith('/' + id + '/study.html');
                                        }""", arg=target, timeout=10000)
                                        row['destinationLoaded'] = True
                                        row['status'] = 'PASS'
                                    except Exception as exc:
                                        row.update(status='FAIL', error=str(exc)[:300])
                                    results.append(row)
                        finally:
                            page.close()
                finally:
                    browser.close()
        finally:
            server.shutdown()
    report = {'scope': 'Private screen review navigation only', 'productionApproval': False,
              'results': results}
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    failures = sum(r['status'] != 'PASS' for r in results)
    print(f'{len(results) - failures}/{len(results)} navigation checks passed')
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    run()
