"""Exercise the declared New York handoff, consent and camera restoration."""
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/preproduction/qa/SCENE_ROUTE_TEST.json'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
def main():
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT))) as server:
        thread=Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            with sync_playwright() as pw:
                browser=pw.chromium.launch(executable_path=os.environ.get('CHROME_PATH','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
                try:
                    page=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
                    requests=[];errors=[]
                    page.on('request',lambda r:requests.append(r.url))
                    page.on('pageerror',lambda e:errors.append(str(e)))
                    base=f'http://127.0.0.1:{server.server_port}'
                    page.goto(base+'/studies/newyork-w6-s8-r2/view.html')
                    page.wait_for_function('window.studyReady && !!document.querySelector("button[aria-label]")')
                    page.locator('button[aria-label]').click()
                    focused=page.evaluate('studyPose()')
                    page.get_by_role('button',name='Next',exact=True).click()
                    assert page.get_by_role('button',name='Continue to scene').is_visible()
                    assert not any('/newyork-portal-w6-9/' in u for u in requests)
                    page.get_by_role('button',name='Cancel',exact=True).click()
                    assert page.get_by_role('button',name='Next',exact=True).is_visible()
                    page.get_by_role('button',name='Next',exact=True).click()
                    page.get_by_role('button',name='Continue to scene').click()
                    page.wait_for_url('**/newyork-portal-w6-9/view.html')
                    page.wait_for_function('window.studyReady')
                    evidence=page.evaluate('studyEvidence()')
                    assert evidence['glError']==0 and evidence['drawCalls']>0 and evidence['visiblePixels']>100
                    page.go_back()
                    page.wait_for_function('window.studyReady && !document.querySelector("section")?.hidden')
                    restored=page.evaluate('studyPose()')
                    assert focused==restored,(focused,restored)
                    assert not errors,errors
                    report={'status':'PASS','scope':'Declared w6-8 to w6-9 consent, cancellation, real geometry and return',
                        'browser':browser.version,'destinationEvidence':evidence,'cameraRestored':True,
                        'routeSha256':sha256((ROOT/'studies/scene_routes.json').read_bytes()).hexdigest(),
                        'interactionSha256':sha256((ROOT/'studies/interaction.js').read_bytes()).hexdigest()}
                    OUT.write_text(json.dumps(report,indent=2)+'\n')
                finally:browser.close()
        finally:server.shutdown();thread.join()
    print('PASS declared scene route')
if __name__=='__main__':main()
