"""Exercise the inherited gated player on its actual loopback server."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction/qa'
checks={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
 page.goto('http://127.0.0.1:8766/')
 page.locator('#start').click();assert page.locator('#permission').is_visible()
 page.locator('#deny').click();assert page.locator('#entry').is_visible();checks['permission_cancel']=True
 page.locator('#start').click();page.locator('#allow').click()
 page.wait_for_function("window.previsFrame?.id==='w1-2'",timeout=30000)
 page.locator('#next').click()
 page.wait_for_function("window.previsFrame?.id==='w1-4'",timeout=30000)
 page.locator('#discover').click();assert page.locator('#story').is_visible();page.locator('#closeStory').click()
 page.locator('#back').click();page.wait_for_function("window.previsFrame?.id==='w1-2'",timeout=30000)
 checks['gated_transition_inspect_back']=True
 page.locator('#reset').click();assert page.locator('#entry').is_visible();checks['reset']=True
 page.locator('#catalog').click();assert page.locator('#titles button').count()==205
 page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');checks['catalogue_mobile']=True
 b.close()
(O/'PILOT_LOCAL_TESTS.json').write_text(json.dumps(checks,indent=2));print(checks)
