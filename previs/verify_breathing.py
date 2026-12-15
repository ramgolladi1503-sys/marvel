"""Check actual framebuffer change from the apartment's glTF morph target."""
from pathlib import Path
from io import BytesIO
import base64
import hashlib
import json
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    page=b.new_page(viewport={'width':1100,'height':760},reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8767/previs/stage.html?id=bruce_apartment_v1&ui=1')
    page.wait_for_function('window.studyReady || window.studyError',timeout=30000)
    assert not page.evaluate('window.studyError')
    def framebuffer():
        data=page.evaluate("() => {study.draw();return document.querySelector('canvas').toDataURL('image/png')}")
        return BytesIO(base64.b64decode(data.split(',')[1]))
    before=np.array(Image.open(framebuffer()).convert('RGB'),dtype=np.int16)
    page.get_by_role('button',name='Play breathing study').click()
    after=np.array(Image.open(framebuffer()).convert('RGB'),dtype=np.int16)
    changed=int(np.any(abs(after-before)>2,axis=2).sum())
    assert changed>100,changed
    page.get_by_role('button',name='Reset view').click()
    reset=np.array(Image.open(framebuffer()).convert('RGB'),dtype=np.int16)
    assert np.array_equal(before,reset)
    e=page.evaluate('study.evidence()')
    assert e['glError']==0 and e['drawElements']>0 and not errors
    frames=R/'docs/preproduction/studies/breathing-motion'
    frames.mkdir(parents=True,exist_ok=True)
    capture=b.new_page(viewport={'width':1100,'height':760},reduced_motion='reduce')
    capture.goto('http://127.0.0.1:8767/previs/stage.html?id=bruce_apartment_v1')
    capture.wait_for_function('window.studyReady || window.studyError',timeout=30000)
    assert not capture.evaluate('window.studyError')
    frame_rows=[]
    for label,value in [('neutral',0),('inhaled',1)]:
        capture.evaluate('(v)=>study.setMorph(v)',value)
        f=frames/(label+'.png')
        capture.screenshot(path=str(f))
        frame_rows.append({'frame':f.name,'morph':value,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'evidence':capture.evaluate('study.evidence()')})
    (frames/'manifest.json').write_text(json.dumps({'eventId':'w2-s2','status':'PROPOSED_REVIEW_REQUIRED','frames':frame_rows},indent=2))
    capture.close()
    motion=b.new_page(viewport={'width':800,'height':600},reduced_motion='no-preference')
    motion.goto('http://127.0.0.1:8767/previs/stage.html?id=bruce_apartment_v1&ui=1')
    motion.wait_for_function('window.studyReady || window.studyError',timeout=30000)
    assert not motion.evaluate('window.studyError')
    motion.get_by_role('button',name='Play breathing study').click()
    motion.wait_for_function('study.renderer.morph > 0.3',timeout=30000)
    peak=motion.evaluate('study.renderer.morph')
    motion.get_by_role('button',name='Reset view').click()
    assert motion.evaluate('study.renderer.morph')==0
    motion.wait_for_timeout(500)
    assert motion.evaluate('study.renderer.morph')==0
    motion.close()
    result={'status':'PASS','scope':'Reduced-motion breathing morph changes the framebuffer and resets exactly','changedPixels':changed,'animatedMorphObserved':peak,'resetCancelsAnimation':True,'evidence':e,'pageErrors':errors,'browser':b.version}
    b.close()
(R/'docs/preproduction/qa/BREATHING_MORPH_TEST.json').write_text(json.dumps(result,indent=2))
print('Breathing framebuffer and reset passed',changed)
