"""Capture proposed w1-s2 device studies. Frames remain pending visual review."""
from pathlib import Path
import json,hashlib
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction';D=O/'studies/workshop-sculpt';D.mkdir(parents=True,exist_ok=True)
asset=json.loads((R/'assets/preproduction/workshop-sculpt/manifest.json').read_text())
scene=json.loads((R/'previs/scenes.json').read_text())[asset['id']]
source=json.loads((R/'data/r6_shooting_registry.json').read_text())['scenes']['w1-s2']
rows=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':1440,'height':900},device_scale_factor=1,reduced_motion='reduce')
 for n,key in enumerate(scene['keys']):
  page.goto('http://127.0.0.1:8767/previs/stage.html?id='+asset['id']+'&frame='+str(n))
  page.wait_for_function('window.studyReady || window.studyError',timeout=30000)
  assert not page.evaluate('window.studyError')
  e=page.evaluate('window.study.evidence()')
  assert e['glError']==0 and e['drawElements']>0 and e['nonclearPixels']>100,e
  f=D/(str(n+1)+'.png');page.screenshot(path=str(f))
  rows.append(dict(slot=n+1,phase=['establish','approach','hold'][n],camera=key,evidence=e,frame=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),browser=b.version,viewport=[1440,900],dpr=1,status='CAPTURED_REVIEW_REQUIRED'))
 b.close()
manifest={'eventId':'w1-s2','kind':'observation','sourceDetail':source['source_detail'],'sourcePage':source['source_page'],'sourceUrl':source['plot_source'],'sceneId':scene['sceneId'],'asset':asset,'cameraContract':'previs/scenes.json','intent':'Establish the workshop station and approach the non-graphic device replacement.','interaction':scene['interaction'],'exit':'Return to the workshop anchor; keep this companion observation separate from recap.','limitations':['Static figures; replacement animation absent','No collision validation','Workshop layout interpretive','Visual review pending'],'panels':rows}
manifest['referenceArt']='reference-art/w1-s2.png'
(D/'manifest.json').write_text(json.dumps(manifest,indent=2))
print('Captured',len(rows),'proposed event frames')
