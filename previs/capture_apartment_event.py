"""Capture two distinct proposed press-room shots without asserting venue identity."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction'
read=lambda p:json.loads(p.read_text())
a=read(R/'assets/preproduction/breathing-apartment/manifest.json');scenes=read(R/'previs/scenes.json');source=read(R/'data/r6_shooting_registry.json')['scenes']
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':1440,'height':900},device_scale_factor=1)
 for key,eid in [('bruce_apartment_v1','w2-s2')]:
  d=O/'events'/eid;d.mkdir(parents=True,exist_ok=True);rows=[]
  for n,k in enumerate(scenes[key]['keys']):
   page.goto('http://127.0.0.1:8767/previs/stage.html?id='+a['id']+'&scene='+key+'&frame='+str(n))
   page.wait_for_function('window.studyReady || window.studyError',timeout=30000)
   assert not page.evaluate('window.studyError')
   ev=page.evaluate('study.evidence()');assert ev['glError']==0 and ev['drawElements']>0 and ev['nonclearPixels']>100
   f=d/(str(n+1)+'.png');page.screenshot(path=str(f))
   rows.append({'slot':n+1,'phase':['establish','approach','hold'][n],'camera':k,'evidence':ev,'frame':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'browser':b.version,'viewport':[1440,900],'dpr':1,'status':'CAPTURED_REVIEW_REQUIRED'})
  s=source[eid]
  m={'referenceArt':'reference-art/breathing-apartment.png','eventId':eid,'kind':s['kind'],'sourceDetail':s['source_detail'],'sourcePage':s['source_page'],'sourceUrl':s['plot_source'],'sceneId':scenes[key]['sceneId'],'asset':a,'cameraContract':'previs/scenes.json','sceneKey':key,'intent':'Frame a quiet apartment observation; layout and performance remain interpretive.','interaction':scenes[key]['interaction'],'limitations':scenes[key]['limitations'],'panels':rows}
  (d/'manifest.json').write_text(json.dumps(m,indent=2))
 b.close()
