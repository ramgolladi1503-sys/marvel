"""Private review checks. Requires the loopback static server on port 8767."""
from pathlib import Path
import json,hashlib
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction'
read=lambda p:json.loads(p.read_text())
screens=read(O/'SCREEN_MANIFEST.json'); reg=read(R/'data/r6_shooting_registry.json')
assert len(screens)==36 and sum(len(s['edges']) for s in screens)==107
atlas=read(R/'data/source_atlas.json')
assert set(atlas['events'])==set(reg['scenes'])
assert all(atlas['events'][k]['detail']==v['source_detail'] for k,v in reg['scenes'].items())
assert all(l['target'] in reg['scenes'] for s in reg['scenes'].values() for l in s['source_links'])
assert len(reg['chapters'])==205 and len(reg['scenes'])==2139
assert set(x for c in reg['chapters'] for x in c['story']+c['observations'])==set(reg['scenes'])
for c in reg['chapters']:
 assert all(reg['scenes'][x]['kind']=='recap' for x in c['story'])
 assert all(reg['scenes'][x]['kind']=='observation' for x in c['observations'])
for x in read(O/'qa/GEOMETRY_BROWSER.json'):
 assert x['status']=='GEOMETRY_RENDER_PASS' and x['glError']==0 and x['drawElements']>0 and x['nonclearPixels']>100
 assert hashlib.sha256((O/x['capture']).read_bytes()).hexdigest()==x['sha256']
checks={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':960,'height':640},reduced_motion='no-preference');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 base='http://127.0.0.1:8767/'
 page.goto(base+'docs/preproduction/index.html');page.get_by_role('button',name='View destination 02').click()
 assert '02' in page.locator('#detail h2').inner_text();checks['screen_edge_navigation']=True
 page.get_by_role('button',name='Story paths').click();page.locator('#detail button').first.click()
 assert page.locator('#event-detail').is_visible();checks['event_detail']=True
 page.goto(base+'previs/stage.html?id=severed_causeway_v1&ui=1')
 page.wait_for_function('window.studyReady || window.studyError');assert not page.evaluate('window.studyError')
 before=page.evaluate('window.study.pose().eye');page.get_by_role('button',name='Play camera').click()
 page.wait_for_function('(before)=>window.study.pose().eye.some((v,i)=>Math.abs(v-before[i])>.01)',arg=before,timeout=30000)
 during=page.evaluate('window.study.pose().eye');assert before!=during,(before,during)
 page.get_by_role('button',name='Reset view').click();after=page.evaluate('window.study.pose().eye');assert before==after
 checks['camera_play_reset']=True
 page.locator('#wire').check();checks['wireframe_toggle']=True
 page.locator('#wire').uncheck()
 page.mouse.move(600,400);page.mouse.down();page.mouse.move(700,450,steps=5);page.mouse.up()
 assert page.evaluate('window.study.pose().eye')!=before;checks['orbit']=True
 page.get_by_role('button',name='Inspect break').click()
 assert page.evaluate('window.study.pose().eye')!=before;checks['locator_action']=True
 checks['browser_errors']=errors;assert not errors
 b.close()
checks.update(source_ids=True,recap_observation_separation=True,geometry_capture_hashes=True)
(O/'qa/REVIEW_TESTS.json').write_text(json.dumps(checks,indent=2));print(checks)
