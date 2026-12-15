"""Browser evidence for proposed 2D frames. Requires the local review server."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/preproduction/cinematic-qa'
OUT.mkdir(parents=True, exist_ok=True)
checks = []
def check(label, result):
    checks.append({'check': label, 'pass': bool(result)})
    if not result:
        raise AssertionError(label)

with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
        headless=True)
    page = browser.new_page(viewport={'width': 1440, 'height': 900})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8767/cinematic/panels.html')
    page.wait_for_function("document.querySelector('#frame')?.naturalWidth > 0")
    check('Initial frame decoded', page.locator('#frame').is_visible())
    page.get_by_role('button', name='Approach').click()
    page.wait_for_function("document.querySelector('#frame')?.src.includes('approach.webp') && document.querySelector('#frame').naturalWidth > 0")
    check('Approach frame selected', page.get_by_role('button', name='Approach').get_attribute('aria-pressed') == 'true')
    page.get_by_role('button', name='Hold').click()
    page.wait_for_function("document.querySelector('#frame')?.src.includes('hold.webp') && document.querySelector('#frame').naturalWidth > 0")
    check('Hold frame decoded', page.locator('#frame').is_visible())
    page.screenshot(path=str(OUT / 'panel-review-desktop.png'), full_page=True)
    page.get_by_role('searchbox').fill('no-such-event-xyz')
    check('Empty search handled', page.locator('#heading').inner_text() == 'No matching frames')
    page.get_by_role('searchbox').fill('w1-2')
    page.wait_for_function("document.querySelector('#frame')?.naturalWidth > 0")
    check('Event search resolves', 'w1-2' in page.locator('#heading').inner_text())
    page.set_viewport_size({'width': 390, 'height': 844})
    check('Mobile fits viewport', page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    page.screenshot(path=str(OUT / 'panel-review-mobile.png'), full_page=True)
    check('No page errors', not errors)
    browser.close()
(OUT / 'panel-viewer-tests.json').write_text(json.dumps({'scope': '2D review viewer', 'checks': checks}, indent=2) + '\n')
print(json.dumps(checks, indent=2))
