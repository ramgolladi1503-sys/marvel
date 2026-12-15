"""Verify private opening journey and source-linked visual evidence on loopback."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction';checks={}
for eid in ['w3-s5','w3-s7','w5-s7','w2-s7','w2-s4','w2-s3','w2-s1','w2-s2','w1-9','w1-8','w1-s1','w1-s2','w1-1','w1-2','w1-4','w1-s7','w1-7','w1-11','w4-9']:
 m=json.loads((O/'events'/eid/'manifest.json').read_text())
 assert m['eventId']==eid
 asset=R/m['asset']['file'];assert hashlib.sha256(asset.read_bytes()).hexdigest()==m['asset']['sha256']
 for p in m['panels']:
  assert p['evidence']['glError']==0 and p['evidence']['drawElements']>0 and p['evidence']['nonclearPixels']>100
  assert hashlib.sha256((O/'events'/eid/p['frame']).read_bytes()).hexdigest()==p['sha256']
 checks[eid+'_frames']=True
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':1100,'height':760},reduced_motion='no-preference');errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:8767/previs/journey.html')
 page.wait_for_function("document.querySelector('iframe')?.contentWindow?.studyReady",timeout=90000)
 frame=lambda:page.frames[-1]
 original=frame().evaluate('study.pose()')
 page.get_by_role('button',name='Stark cave').click();assert page.locator('#gate').is_visible()
 page.get_by_role('button',name='Cancel',exact=True).click();assert frame().evaluate('study.pose()')==original
 checks['permission_cancel_preserves_view']=True
 page.get_by_role('button',name='Bridge break').click();page.get_by_role('button',name='Allow title').click()
 page.wait_for_function("document.querySelector('iframe')?.contentWindow?.study?.id==='asgard_severed_v1' && document.querySelector('iframe')?.contentWindow?.studyReady",timeout=90000)
 before=frame().evaluate('study.pose()')
 frame().get_by_role('button',name='Compare intact').click(timeout=90000)
 frame().get_by_role('button',name='Compare severed').wait_for(timeout=90000)
 assert frame().evaluate('study.pose()')==before
 assert frame().evaluate('study.evidence().glError')==0
 frame().get_by_role('button',name='Compare severed').click();checks['same_camera_state_comparison']=True
 frame().get_by_role('button',name='Play camera').click()
 frame().wait_for_function('(p)=>study.pose().eye.some((v,i)=>Math.abs(v-p.eye[i])>.01)',arg=before,timeout=30000)
 checks['camera_motion']=True
 page.get_by_role('button',name='Back',exact=True).first.click()
 page.wait_for_function("document.querySelector('iframe')?.contentWindow?.study?.id==='asgard_arrival_v2' && document.querySelector('iframe')?.contentWindow?.studyReady",timeout=90000)
 assert frame().evaluate('study.pose()')==original
 checks['back_restores_pose']=True
 page.evaluate("()=>{document.querySelector('#choices button').click();document.querySelector('#cancel').click()}")
 page.wait_for_timeout(300)
 assert page.locator('iframe').count()==1 and frame().evaluate('study.pose()')==original
 checks['cancel_loading_retains_scene']=True
 checks['page_errors']=errors;assert not errors,errors
 b.close()
(O/'qa/JOURNEY_V2_TESTS.json').write_text(json.dumps(checks,indent=2));print(checks)
