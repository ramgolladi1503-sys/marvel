"""Verify the private Asgard comparison against its two actual WebGL assets."""
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json, os
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
STUDY=ROOT/'studies/asgard-w4-9-r3'
OUT=ROOT/'docs/preproduction/qa/asgard-state-comparison'

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def digest(data):return sha256(data).hexdigest()

def main():
    OUT.mkdir(parents=True,exist_ok=True)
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
                    page.goto(f'http://127.0.0.1:{server.server_port}/studies/asgard-w4-9-r3/view.html')
                    page.wait_for_function('window.studyReady === true')
                    assert not any('asgard-severed.glb' in r for r in requests)
                    frames=[]
                    for state in ('intact','severed','intact'):
                        if page.evaluate('studyState()')!=state:
                            page.locator('#state').click()
                            page.wait_for_function('(s)=>studyState()===s',arg=state)
                        evidence=page.evaluate('studyEvidence()')
                        assert evidence['drawCalls']>0 and evidence['triangles']>0 and evidence['visiblePixels']>100 and evidence['glError']==0
                        if len(frames)<2:
                            data=page.screenshot()
                            file=state+'.png';(OUT/file).write_bytes(data)
                            frames.append({'state':state,'file':file,'sha256':digest(data),'evidence':evidence})
                    assert any('asgard-severed.glb' in r for r in requests) and not errors,errors
                    report={'status':'PASS','scope':'Manual architectural state comparison only','browser':browser.version,
                            'restored':True,'frames':frames,'sources':{n:digest((STUDY/n).read_bytes()) for n in ('states.json','view.js','webgl.glb','asgard-severed.glb')}}
                    (OUT/'report.json').write_text(json.dumps(report,indent=2)+'\n')
                finally:browser.close()
        finally:server.shutdown();thread.join()
    print('PASS Asgard state comparison')

if __name__=='__main__':main()
