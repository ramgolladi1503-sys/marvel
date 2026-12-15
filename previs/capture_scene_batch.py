"""Capture the three independent companion studies from actual WebGL."""
from pathlib import Path
import json,hashlib
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction'
read=lambda p:json.loads(p.read_text())
scenes=read(R/'previs/scenes.json');source=read(R/'data/r6_shooting_registry.json')['scenes']
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':1440,'height':900},device_scale_factor=1,reduced_motion='reduce')
 for folder,aid,eid in [('expo-kitchen','expo_kitchen_v1','w3-s5'),('diner-encounter','diner_encounter_v1','w3-s7'),('radio-bedroom','radio_bedroom_v1','w5-s7')]:
  asset=read(R/f'assets/preproduction/{folder}/manifest.json');d=O/'events'/eid;d.mkdir(parents=True,exist_ok=True);rows=[]
  for n,key in enumerate(scenes[aid]['keys']):
   page.goto(f'http://127.0.0.1:8767/previs/stage.html?id={aid}&frame={n}')
   page.wait_for_function('window.studyReady || window.studyError',timeout=30000)
   assert not page.evaluate('window.studyError')
   e=page.evaluate('study.evidence()');assert e['glError']==0 and e['drawElements']>0 and e['nonclearPixels']>100
   f=d/(str(n+1)+'.png');page.screenshot(path=str(f))
   rows.append({'slot':n+1,'phase':['establish','approach','hold'][n],'camera':key,'evidence':e,'frame':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'browser':b.version,'viewport':[1440,900],'dpr':1,'status':'CAPTURED_REVIEW_REQUIRED'})
  s=source[eid];m={'eventId':eid,'kind':s['kind'],'sourceDetail':s['source_detail'],'sourcePage':s['source_page'],'sourceUrl':s['plot_source'],'sceneId':scenes[aid]['sceneId'],'asset':asset,'cameraContract':'previs/scenes.json','referenceArt':'reference-art/'+aid+'.png','interaction':scenes[aid]['interaction'],'limitations':scenes[aid]['limitations'],'panels':rows}
  (d/'manifest.json').write_text(json.dumps(m,indent=2))
 b.close()
print('Captured 9 proposed frames')
