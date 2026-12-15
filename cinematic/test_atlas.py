"""Local browser checks for the private 2D review. Requires Playwright and Chrome."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/preproduction/cinematic-qa'
OUT.mkdir(parents=True, exist_ok=True)
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
BASE = 'http://127.0.0.1:8767'
checks = []
def check(name, condition):
    checks.append({'check': name, 'pass': bool(condition)})
    if not condition:
        raise AssertionError(name)

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, headless=True)
    page = browser.new_page(viewport={'width': 1440, 'height': 900}, reduced_motion='reduce')
    page.add_init_script("window.__scorePlayers=[];const NativeAudio=window.Audio;window.Audio=function(...args){const a=new NativeAudio(...args);window.__scorePlayers.push(a);return a;};")
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/cinematic/index.html?world=asgard')
    page.wait_for_selector('#art-b.active, #art-a.active')
    check('Reviewed atlas image decoded', page.locator('img.active').evaluate('(i)=>i.naturalWidth>0'))
    page.screenshot(path=str(OUT / 'atlas-desktop.png'), full_page=True)
    page.get_by_role('button', name='Wakanda', exact=True).click()
    page.wait_for_function("document.querySelector('img.active')?.src.includes('wakanda')")
    check('World selection changes artwork', True)
    page.get_by_role('button', name='Enter Wakanda').click()
    check('World lists linked stories', page.locator('.list button').count() > 0)
    page.get_by_role('button', name='Stories', exact=True).click()
    page.get_by_role('searchbox').fill('Iron Man (2008')
    page.get_by_role('button', name='Iron Man (2008 film)', exact=True).click()
    check('Title permission required', page.locator('#gate').evaluate('(d)=>d.open'))
    page.get_by_role('button', name='Cancel', exact=True).click()
    check('Cancel hides details', not page.locator('.reveal').count())
    page.get_by_role('button', name='Iron Man (2008 film)', exact=True).click()
    page.get_by_role('button', name='Allow title').click()
    page.locator('.list button').first.click()
    check('Scene detail initially hidden', not page.locator('.reveal').count())
    page.get_by_role('button', name='Reveal moment').click()
    check('Explicit reveal displays source detail', page.locator('.reveal').count() == 1)
    page.get_by_role('button', name='Permissions', exact=True).click()
    page.get_by_role('button', name='Lock Iron Man (2008 film)').click()
    page.get_by_role('button', name='Done').click()
    check('Revocation clears revealed scene', not page.locator('.reveal').count())
    page.goto(BASE + '/cinematic/index.html?event=w1-2')
    page.get_by_role('button', name='Allow title').click()
    page.wait_for_selector('#focal:not([hidden])')
    check('Pilot focal point available', page.get_by_role('button', name='Inspect Yinsen').count() == 1)
    page.screenshot(path=str(OUT / 'pilot-scene-desktop.png'), full_page=True)
    page.get_by_role('button', name='Inspect Yinsen').click()
    check('Pilot focal point reveals short beat', 'chance to survive' in page.locator('.reveal').inner_text())
    page.get_by_role('button', name='Next →').click()
    check('Next follows the source sequence', 'w1-3' in page.locator('.eyebrow').first.inner_text().lower())
    page.get_by_role('button', name='Motion off').click()
    page.get_by_role('button', name='Play move').click()
    page.wait_for_timeout(350)
    check('Camera playback advances', int(page.locator('#scrub').input_value()) > 0)
    page.get_by_role('button', name='Sound off').click()
    check('Sound is opt-in', page.get_by_role('button', name='Sound on').count() == 1)
    page.wait_for_function("window.__scorePlayers.some(a=>!a.paused && a.currentTime>0.1)")
    check('Original score plays after opt-in', True)
    page.get_by_role('button', name='Sound on').click()
    page.set_viewport_size({'width': 390, 'height': 844})
    page.goto(BASE + '/cinematic/index.html?world=asgard')
    page.wait_for_selector('img.active')
    page.screenshot(path=str(OUT / 'atlas-mobile.png'), full_page=True)
    check('Mobile has no horizontal overflow', page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    check('No browser errors', not errors)
    browser.close()
(OUT / 'results.json').write_text(json.dumps({'mode': '2D browser review', 'checks': checks}, indent=2) + '\n')
print(json.dumps(checks, indent=2))
