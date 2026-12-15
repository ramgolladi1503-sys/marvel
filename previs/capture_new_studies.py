"""Capture source-linked domestic and school studies with actual WebGL."""
from pathlib import Path
import json,hashlib
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction'
scenes=json.loads((R/'previs/scenes.json').read_text())
source=json.loads((R/'data/r6_shooting_registry.json').read_text())['scenes']
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':1440,'height':900},device_scale_factor=1,reduced_motion='reduce')
 for folder,aid,eid in [('westview-dinner','westview_dinner_v1','w39.1-4'),('restored-school','restored_school_v1','w68-8')]:
  asset=json.loads((R/f'assets/preproduction/{folder}/manifest.json').read_text());d=O/'events'/eid;d.mkdir(parents=True,exist_ok=True);rows=[]
  for n,key in enumerate(scenes[aid]['keys']):
   page.goto(f'http://127.0.0.1:8767/previs/stage.html?id={aid}&frame={n}')
   page.wait_for_function('window.studyReady || window.studyError',timeout=90000)
   assert not page.evaluate('window.studyError')
   ev=page.evaluate('study.evidence()')
   assert ev['glError']==0 and ev['drawElements']>0 and ev['nonclearPixels']>100
   f=d/f'{n+1}.png';page.screenshot(path=str(f))
   rows.append({'slot':n+1,'phase':['establish','approach','hold'][n],'camera':key,'evidence':ev,'frame':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'browser':b.version,'viewport':[1440,900],'dpr':1,'status':'CAPTURED_REVIEW_REQUIRED'})
  s=source[eid]
  m={'eventId':eid,'kind':s['kind'],'sourceDetail':s['source_detail'],'sourcePage':s['source_page'],'sourceUrl':s['plot_source'],'sceneId':scenes[aid]['sceneId'],'asset':asset,'cameraContract':'previs/scenes.json','referenceArt':None,'interaction':scenes[aid]['interaction'],'limitations':scenes[aid]['limitations'],'panels':rows}
  (d/'manifest.json').write_text(json.dumps(m,indent=2))
 b.close()
print('Captured 6 source-linked WebGL frames')
