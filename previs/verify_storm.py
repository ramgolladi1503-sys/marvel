"""Verify storm playback changes the actual WebGL framebuffer."""
from pathlib import Path
from io import BytesIO
import base64,json,hashlib
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    page=b.new_page(viewport={'width':1100,'height':760},reduced_motion='reduce')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8767/previs/stage.html?id=storm_shelter_v1&ui=1')
    page.wait_for_function('window.studyReady || window.studyError',timeout=30000)
    assert not page.evaluate('window.studyError')
    def pixels():
        data=page.evaluate("() => {study.draw();return document.querySelector('canvas').toDataURL('image/png')}")
        return np.array(Image.open(BytesIO(base64.b64decode(data.split(',')[1]))).convert('RGBA'),dtype=np.int16)
    before=pixels()
    page.get_by_role('button',name='Play storm study').click()
    after=pixels()
    changed=int(np.any(abs(after-before)>2,axis=2).sum())
    assert changed>30,changed
    page.get_by_role('button',name='Reset view').click()
    assert np.array_equal(before,pixels())
    page.get_by_role('button',name='Reveal observation').click()
    assert page.get_by_role('status').inner_text()=='Hulk shelters Betty from a storm.'
    e=page.evaluate('study.evidence()');assert e['glError']==0 and e['drawElements']>0 and not errors
    motion=b.new_page(viewport={'width':800,'height':600},reduced_motion='no-preference')
    motion.goto('http://127.0.0.1:8767/previs/stage.html?id=storm_shelter_v1&ui=1')
    motion.wait_for_function('window.studyReady || window.studyError',timeout=30000)
    assert not motion.evaluate('window.studyError')
    motion.get_by_role('button',name='Play storm study').click()
    motion.wait_for_function('study.renderer.rainTime > .1',timeout=30000)
    motion.get_by_role('button',name='Reset view').click()
    assert motion.evaluate('study.renderer.rainTime')==0
    result={'status':'PASS','scope':'Rain framebuffer change, playback, reveal and reset','changedPixels':changed,'evidence':e,'pageErrors':errors,'browser':b.version}
    b.close()
(R/'docs/preproduction/qa/STORM_MOTION_TEST.json').write_text(json.dumps(result,indent=2))
print('Storm motion and reset passed',changed)
