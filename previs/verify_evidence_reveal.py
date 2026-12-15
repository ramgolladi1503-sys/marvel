"""Verify the neutral evidence insert's explicit reveal and reset in WebGL."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    page=browser.new_page(viewport={'width':1100,'height':760},reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8767/previs/stage.html?id=stark_evidence_table_v1&ui=1')
    page.wait_for_function('window.studyReady || window.studyError',timeout=30000)
    assert not page.evaluate('window.studyError')
    evidence=page.evaluate('study.evidence()')
    assert evidence['drawElements']>0 and evidence['nonclearPixels']>100 and evidence['glError']==0
    before=page.evaluate('study.pose()')
    status=page.get_by_role('status')
    assert not status.is_visible()
    page.get_by_role('button',name='Reveal discovery').click()
    assert status.is_visible() and status.inner_text()=='Pepper uncovers Stane’s deals.'
    after=page.evaluate('study.pose()')
    assert before!=after
    page.get_by_role('button',name='Reset view').click()
    assert not status.is_visible() and page.evaluate('study.pose()')==before
    assert not errors,errors
    result={'status':'PASS','scope':'Neutral evidence insert reveal, camera focus and reset only','evidence':evidence,'before':before,'after':after,'pageErrors':errors,'browser':browser.version}
    browser.close()
(R/'docs/preproduction/qa/EVIDENCE_REVEAL_TEST.json').write_text(json.dumps(result,indent=2))
print('Evidence reveal and reset passed')
