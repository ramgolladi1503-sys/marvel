"""Exercise the private viewer in Chrome with software WebGL."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import hashlib, json
from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=HERE/'evidence'
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def main():
    OUT.mkdir(exist_ok=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(ROOT)))
    Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/previs/award-venue-pilot/'
    result={'scope':'w1-s1 venue context only','approval':'NONE','checks':{},'captures':{}}
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
                headless=True,args=['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            result['browser']=browser.version
            result['assetSha256']=json.loads((HERE/'study.json').read_text())['sha256']
            page=browser.new_page(viewport={'width':1280,'height':900})
            requests=[];errors=[]
            page.on('request',lambda r:requests.append(r.url))
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url,wait_until='networkidle')
            assert not any('.glb' in r or 'study.json' in r for r in requests)
            result['checks']['consentBeforeGeometry']=True
            page.locator('#allow').click()
            page.wait_for_function('window.awardVenueReady || !document.querySelector("#error").hidden',timeout=90000)
            assert page.locator('#error').is_hidden(),page.locator('#error').inner_text()
            def evidence(): return page.evaluate('awardVenueEvidence()')
            def capture(name):
                path=OUT/(name+'.png')
                page.screenshot(path=str(path),full_page=True)
                result['captures'][name]=hashlib.sha256(path.read_bytes()).hexdigest()
            initial=evidence()
            assert initial['glError']==0 and initial['drawCalls']>0 and initial['nonclearPixels']>1000,initial
            result['initial']=initial
            result['checks']['drawAndFramebuffer']=True
            capture('01-establish')
            page.locator('#play').click()
            page.wait_for_function('(p) => JSON.stringify(awardVenuePose()) !== JSON.stringify(p)',arg=initial['pose'],timeout=90000)
            moved=evidence()
            assert moved['pose']!=initial['pose'] and moved['checksum']!=initial['checksum'],(initial,moved)
            result['checks']['cameraPlayback']=True
            page.locator('#marker').click()
            assert 'Rhodey accepts an award for the absent Tony' in page.locator('#reveal').inner_text()
            assert page.locator('#next').is_disabled()
            page.locator('#inspect').click()
            assert 'unmodeled' in page.locator('#status').inner_text()
            assert page.locator('#next').is_enabled()
            result['checks']['markerAndInspectionGate']=True
            page.locator('#next').click()
            assert 'w1-s2' in page.locator('#reveal').inner_text()
            assert page.locator('#destination a').is_visible()
            assert page.locator('#destination a').get_attribute('href')=='../stark-workshop-pilot/'
            assert page.request.get(url+'../stark-workshop-pilot/').status==200
            page.locator('#back').click()
            page.locator('#reset').click()
            reset=evidence()
            assert reset['pose']==initial['pose']
            result['checks']['explicitCompanionLinkAndReturn']=True
            canvas=page.locator('canvas')
            canvas.focus();canvas.press('ArrowRight')
            orbit=evidence()
            assert orbit['pose']!=reset['pose'] and orbit['checksum']!=reset['checksum']
            result['checks']['keyboardOrbit']=True
            page.emulate_media(reduced_motion='reduce')
            page.locator('#play').click()
            assert evidence()['pose']!=orbit['pose']
            result['checks']['reducedMotion']=True
            capture('02-camera-end')
            page.set_viewport_size({'width':390,'height':844})
            page.wait_for_timeout(300)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert evidence()['glError']==0
            result['checks']['mobileFit']=True
            capture('03-mobile')
            assert not errors,errors
            browser.close()
            result['status']='PASS'
    finally:
        server.shutdown();server.server_close()
    (OUT/'browser-results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result['checks'],indent=2))

if __name__=='__main__':main()
